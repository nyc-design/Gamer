# gamer_shared/http/token_provider.py

"""ZITADEL machine-to-machine token retrieval.

Every backend service authenticates to ZITADEL with its own service account
(``client_credentials``) to call other services. Minting is expensive relative
to a request, and Cloud Run cold-starts constantly, so tokens are looked up
through the shared two-tier cache before ZITADEL is ever called::

    in-process  ──►  Upstash Redis  ──►  single-flight lock  ──►  ZITADEL

The lock is what keeps a scale-out burst honest: when fifty instances start at
once and all miss a cold key, one of them mints and the other forty-nine wait
for its write instead of stampeding the token endpoint. Cached tokens are
encrypted before they reach Redis (see :mod:`gamer_shared.cache.encryption`).

A service never wires this by hand: :class:`gamer_shared.runtime.ServiceRuntime`
owns it as ``runtime.token_provider``, sharing the runtime's cache::

    from storage_api.runtime import runtime

    await runtime.token_provider.authorize()
    response = await runtime.token_provider.client.get(f"{settings.library_api_url}/internal/library")

Authlib attaches the access token to the request automatically.
"""

from __future__ import annotations

import asyncio
import hashlib
import time
from collections.abc import Mapping
from typing import Any, cast

import httpx
from authlib.integrations.httpx_client import AsyncOAuth2Client
from authlib.oauth2.rfc6749 import OAuth2Token

from gamer_shared.cache.cache_master import CacheMaster
from gamer_shared.core.errors import AuthenticationError
from gamer_shared.core.logging import get_logger
from gamer_shared.core.settings import SharedSettings

logger = get_logger(__name__)

# Used when ZITADEL does not tell us how long the token lives.
DEFAULT_SERVICE_TOKEN_TTL_SECONDS = 300


class TokenProvider:
    """The service's own ZITADEL machine-to-machine client.

    ``client`` is a plain ``AsyncOAuth2Client``, so any request made through it
    carries the current access token. Pass ``cache`` to share one cache (and one
    Redis connection) with the inbound token verifier.
    """

    def __init__(
        self,
        settings: SharedSettings,
        *,
        cache: CacheMaster | None = None,
        client: AsyncOAuth2Client | None = None,
    ) -> None:
        settings.require_zitadel()

        self.settings = settings
        self.cache = cache or CacheMaster(settings)
        self.client = client or AsyncOAuth2Client(
            client_id=settings.zitadel_client_id,
            client_secret=settings.zitadel_client_secret,
            token_endpoint_auth_method="client_secret_basic",
            leeway=settings.service_token_refresh_margin_seconds,
            timeout=settings.auth_http_timeout_seconds,
        )
        # authorize() alone owns renewal through the distributed cache lock.
        # fetch_token receives endpoint and grant explicitly; request-time
        # Authlib refresh must fail closed rather than mint outside that lock.
        if isinstance(self.client, AsyncOAuth2Client):
            self.client.metadata.pop("token_endpoint", None)
            self.client.metadata.pop("grant_type", None)
            self.client.leeway = settings.service_token_refresh_margin_seconds

        self._granted_scopes: frozenset[str] = frozenset()
        self._lock = asyncio.Lock()

    async def authorize(self) -> dict[str, Any]:
        """Ensure the client holds a live token for Gamer's audience.

        Checks the in-process client token, then the shared cache, then the
        single-flight lock, and only then asks ZITADEL for a new one.
        """

        scopes = self.settings.zitadel_service_token_scopes

        async with self._lock:
            if self._token_is_usable(self.client.token, scopes):
                return dict(self.client.token or {})

            key = self._cache_key(scopes)

            cached, _ = await self.cache.get(key, encrypted=True)

            if isinstance(cached, Mapping) and self._token_is_usable(cached, scopes):
                logger.debug(
                    "Reusing cached ZITADEL service token", scope=cached.get("scope")
                )

                return self._apply_token(dict(cached), scopes)

            # Deliberately a plain lock rather than ``get_or_acquire_lock``: a
            # cached token can be present and still unusable (expired, or
            # missing a protocol scope), and that has to end in a mint rather
            # than in a wait for a write that already happened.
            owner = await self.cache.acquire_lock(
                key, lock_ttl_seconds=self.settings.cache_lock_ttl_seconds
            )

            if owner is None:
                return await self._await_minted_token(key, scopes)

            return await self._mint_with_lock(key, owner, scopes)

    async def _await_minted_token(
        self, key: str, scopes: frozenset[str]
    ) -> dict[str, Any]:
        """Wait for the instance holding the lock to publish its token.

        Each poll also retries the lock, so a holder that died mid-fetch only
        stalls the others until its lock TTL lapses — whoever claims it next
        mints on everyone's behalf.

        A wait that runs out with the lock still held does not fall back to
        minting: the token endpoint is evidently already busy, and piling on is
        the one thing the lock exists to prevent.
        """

        logger.debug(
            "Waiting on another instance to mint a ZITADEL service token",
            service=self.settings.service_name,
        )

        cached, _, owner = await self.cache.wait_or_claim(
            key,
            timeout_seconds=self.settings.cache_lock_wait_seconds,
            poll_interval_seconds=self.settings.cache_lock_poll_interval_seconds,
            lock_ttl_seconds=self.settings.cache_lock_ttl_seconds,
            encrypted=True,
        )

        if isinstance(cached, Mapping) and self._token_is_usable(cached, scopes):
            return self._apply_token(dict(cached), scopes)

        if owner is not None:
            logger.info(
                "Claimed an abandoned ZITADEL service token lock",
                service=self.settings.service_name,
            )

            return await self._mint_with_lock(key, owner, scopes)

        raise AuthenticationError(
            f"Timed out after {self.settings.cache_lock_wait_seconds}s waiting for another instance to mint a ZITADEL service token"
        )

    async def _mint_with_lock(
        self, key: str, owner: str, scopes: frozenset[str]
    ) -> dict[str, Any]:
        """Mint at ZITADEL under the lock, then publish and unlock in one round trip."""

        scope = self.build_scope()
        self.client.scope = scope

        logger.debug(
            "Fetching ZITADEL service token",
            scope=scope,
            service=self.settings.service_name,
        )

        try:
            token = dict(
                await self.client.fetch_token(
                    self.settings.zitadel_token_url,
                    grant_type="client_credentials",
                    scope=scope,
                )
            )

            if not token.get("access_token"):
                raise AuthenticationError("ZITADEL did not return an access token")

        except Exception:
            await self.cache.release_lock(key, owner)

            raise

        self._granted_scopes = scopes

        await self.cache.set_and_release_lock(
            key, token, self._cache_ttl(token), owner, encrypt=True
        )

        return token

    async def access_token(self) -> str:
        """Return a bearer token string for callers that build requests by hand."""

        token = await self.authorize()

        return str(token["access_token"])

    async def invalidate(self, rejected_access_token: str) -> None:
        """Forget a token a callee rejected, so the next ``authorize()`` mints.

        Only drops entries still holding that exact token: when another
        instance has already replaced it, its fresh token is kept rather than
        thrown away and minted again.
        """

        key = self._cache_key(self.settings.zitadel_service_token_scopes)

        async with self._lock:
            if (self.client.token or {}).get("access_token") == rejected_access_token:
                self.client.token = {}

            cached, _ = await self.cache.get(key, encrypted=True)

            if (
                isinstance(cached, Mapping)
                and cached.get("access_token") == rejected_access_token
            ):
                logger.info(
                    "Discarding a rejected ZITADEL service token",
                    service=self.settings.service_name,
                )

                await self.cache.delete(key)

    def build_scope(self) -> str:
        """Render the fixed ZITADEL protocol scopes for this service."""

        return " ".join(sorted(self.settings.zitadel_service_token_scopes))

    def _apply_token(
        self, token: dict[str, Any], scopes: frozenset[str]
    ) -> dict[str, Any]:
        self.client.token = token
        self.client.scope = str(token.get("scope") or self.build_scope())
        self._granted_scopes = scopes

        return token

    def _cache_key(self, scopes: frozenset[str]) -> str:
        """Where this client's token for ``scopes`` is cached.

        Keyed by client_id *and* scope set: two services never share an entry,
        and a token minted for a narrower scope set is never handed to a caller
        asking for a wider one. The scope set is digested to keep the key
        bounded and readable. ``environment`` leads so dev / staging / prod
        never share a credential.
        """

        digest = hashlib.sha256(" ".join(sorted(scopes)).encode("utf-8")).hexdigest()[
            :16
        ]

        return f"{self.settings.environment}:service-token:{self.settings.zitadel_client_id}:{digest}"

    def _cache_ttl(self, token: Mapping[str, Any]) -> int:
        """Seconds ``token`` may stay cached.

        Trimmed by the refresh margin so a cache hit is always usable for at
        least that long — the entry expires before the credential does.
        """

        expires_at = token.get("expires_at")
        expires_in = (
            float(expires_at) - time.time()
            if expires_at is not None
            else token.get("expires_in")
        )

        if expires_in is None or float(expires_in) <= 0:
            return DEFAULT_SERVICE_TOKEN_TTL_SECONDS

        return max(
            int(float(expires_in)) - self.settings.service_token_refresh_margin_seconds,
            0,
        )

    def _token_is_usable(
        self, token: Mapping[str, Any] | None, required: frozenset[str]
    ) -> bool:
        if not token or not token.get("access_token"):
            return False

        if not required <= self._granted_by(token):
            return False

        # Relative TTLs must not be rebased on every cache read. Authlib
        # normalizes expires_in to an absolute expiry when tokens are minted.
        if token.get("expires_at") is None:
            return False

        try:
            # OAuth2Token normalizes in place, so use a fresh expiry-only dict.
            # Excluding expires_in prevents malformed expiry from being rebased.
            normalized = OAuth2Token({"expires_at": token["expires_at"]})
            return (
                normalized.is_expired(
                    leeway=self.settings.service_token_refresh_margin_seconds
                )
                is False
            )

        except (TypeError, ValueError, OverflowError):
            return False

    def _granted_by(self, token: Mapping[str, Any]) -> frozenset[str]:
        """Protocol scopes a token actually carries."""

        scope = token.get("scope")

        if scope:
            return frozenset(str(scope).split())

        return self._granted_scopes

    async def aclose(self) -> None:
        # AsyncOAuth2Client subclasses httpx.AsyncClient, but Authlib ships no
        # type information, so the base class is invisible to the type checker.
        await cast(httpx.AsyncClient, self.client).aclose()
