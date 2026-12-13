# gamer_shared/dependencies/auth/token_verifier.py

"""Local verification of ZITADEL access tokens.

The hot path never calls ZITADEL. Signing keys are resolved through the shared
cache, so a request only reaches the origin when nobody has the key set yet::

    in-process (memory tier)  ──►  Upstash Redis  ──►  single-flight lock  ──►  ZITADEL

That is the same shape the outbound side uses for service tokens (see
:mod:`gamer_shared.http.token_provider`) and for the
same reason: a Cloud Run scale-out that cold-starts fifty instances at once
should cost ZITADEL one JWKS fetch, not fifty.

Verification is always local JWKS validation. This module knows nothing about
the outbound client — a service can verify inbound tokens without holding
credentials of its own.
"""

from __future__ import annotations

import hashlib
import time
from typing import Any

import httpx
import jwt
from jwt import PyJWKSet

from gamer_shared.cache.cache_master import CacheMaster
from gamer_shared.core.errors import AuthenticationError
from gamer_shared.core.logging import get_logger
from gamer_shared.core.settings import SharedSettings

logger = get_logger(__name__)

SUPPORTED_ALGORITHMS = ("RS256", "RS384", "RS512", "ES256", "ES384")

# Used when the service does not configure JWKS_CACHE_SECONDS.
DEFAULT_JWKS_TTL_SECONDS = 3600


class JWKSCache:
    """ZITADEL JWKS cache: in-process, then Redis, then ZITADEL."""

    def __init__(
        self,
        jwks_url: str,
        *,
        cache: CacheMaster | None = None,
        environment: str = "local",
        ttl_seconds: int = DEFAULT_JWKS_TTL_SECONDS,
        min_refresh_seconds: int = 60,
        timeout_seconds: float = 10.0,
        lock_ttl_seconds: float = 10,
        lock_wait_seconds: float = 5.0,
        lock_poll_interval_seconds: float = 0.1,
    ) -> None:
        self._jwks_url = jwks_url
        self._cache = cache or CacheMaster()
        self._ttl_seconds = (
            int(ttl_seconds)
            if ttl_seconds and ttl_seconds > 0
            else DEFAULT_JWKS_TTL_SECONDS
        )
        self._min_refresh_seconds = min_refresh_seconds
        self._timeout_seconds = timeout_seconds
        self._lock_ttl_seconds = lock_ttl_seconds
        self._lock_wait_seconds = lock_wait_seconds
        self._lock_poll_interval_seconds = lock_poll_interval_seconds
        # Keyed by environment and issuer, so dev / staging / prod never share
        # a key set and one instance's rotation cannot poison another's.
        self._cache_key = f"{environment}:jwks:{hashlib.sha256(jwks_url.encode('utf-8')).hexdigest()[:16]}"

        self._fetched_at: float = 0.0

    async def get_signing_key(self, kid: str | None) -> Any:
        """Return the signing key for ``kid``, refetching from ZITADEL on a miss."""

        if not isinstance(kid, str) or not kid.strip():
            raise AuthenticationError(
                "Bearer token requires a nonempty signing key kid"
            )

        key = self._find_key(await self.get_jwks(), kid)

        if key is None and self._can_refresh():
            # A cached key set — ours or Redis' — goes stale the moment ZITADEL
            # rotates. An unknown kid is the only signal we get, so it is worth
            # one origin fetch, rate limited so a stream of forged kids cannot
            # turn into a stream of JWKS requests.
            key = self._find_key(await self.refresh(), kid)

        if key is None:
            raise AuthenticationError(f"No JWKS key matches token kid={kid!r}")

        return key.key

    def _find_key(self, jwks: PyJWKSet, kid: str | None) -> Any:
        """Select only an exact signing-key match; never fall back to a key."""

        if not isinstance(kid, str) or not kid.strip():
            return None

        return next(
            (
                key
                for key in jwks.keys
                if key.key_id == kid and key.public_key_use in (None, "sig")
            ),
            None,
        )

    async def get_jwks(self) -> PyJWKSet:
        """The current key set, read through the cache and fetched only on a miss."""

        payload, _, owner = await self._cache.get_or_acquire_lock(
            self._cache_key, lock_ttl_seconds=self._lock_ttl_seconds
        )

        if payload is not None:
            return PyJWKSet.from_dict(payload)

        if owner is None:
            return await self._await_published_jwks()

        return await self._fetch_with_lock(owner)

    async def _await_published_jwks(self) -> PyJWKSet:
        """Wait for whoever holds the lock to publish the key set.

        Each poll also retries the lock, so a holder that died mid-fetch only
        stalls the others until its lock TTL lapses — whoever claims it next
        fetches on everyone's behalf.
        """

        payload, _, owner = await self._cache.wait_or_claim(
            self._cache_key,
            timeout_seconds=self._lock_wait_seconds,
            poll_interval_seconds=self._lock_poll_interval_seconds,
            lock_ttl_seconds=self._lock_ttl_seconds,
        )

        if payload is not None:
            return PyJWKSet.from_dict(payload)

        if owner is not None:
            logger.info(
                "Claimed an abandoned ZITADEL JWKS lock", jwks_url=self._jwks_url
            )

            return await self._fetch_with_lock(owner)

        raise AuthenticationError(
            f"Timed out after {self._lock_wait_seconds}s waiting for another instance to fetch the ZITADEL JWKS"
        )

    async def _fetch_with_lock(self, owner: str) -> PyJWKSet:
        try:
            payload = await self._fetch_from_origin()

        except Exception:
            await self._cache.release_lock(self._cache_key, owner)

            raise

        await self._cache.set_and_release_lock(
            self._cache_key, payload, self._ttl_seconds, owner
        )

        return PyJWKSet.from_dict(payload)

    async def _fetch_from_origin(self) -> dict[str, Any]:
        logger.debug("Fetching ZITADEL JWKS", jwks_url=self._jwks_url)

        # Stamped before the request, not after: the rate limit exists to cap
        # how often we *ask*, and a failing origin is the case that most needs
        # capping.
        self._fetched_at = time.monotonic()

        async with httpx.AsyncClient(timeout=self._timeout_seconds) as client:
            response = await client.get(self._jwks_url)

        if response.status_code >= 400:
            raise AuthenticationError(
                f"JWKS fetch failed with status {response.status_code}"
            )

        return response.json()

    async def refresh(self) -> PyJWKSet:
        """Drop the cached key set and read it again, which forces a fetch.

        Dropping rather than fetching directly keeps the single-flight lock in
        play, so a rotation seen by every instance at once is still one fetch.
        """

        await self._cache.delete(self._cache_key)

        return await self.get_jwks()

    def _can_refresh(self) -> bool:
        return (time.monotonic() - self._fetched_at) >= self._min_refresh_seconds


class TokenVerifier:
    """Verifies inbound bearer tokens and returns their claims."""

    def __init__(
        self,
        settings: SharedSettings,
        *,
        jwks_cache: JWKSCache | None = None,
        cache: CacheMaster | None = None,
    ) -> None:
        settings.require_zitadel()

        self.settings = settings
        self._jwks_cache = jwks_cache or JWKSCache(
            settings.zitadel_jwks_url,
            cache=cache or CacheMaster(settings),
            environment=settings.environment,
            ttl_seconds=settings.jwks_cache_seconds,
            min_refresh_seconds=settings.jwks_min_refresh_seconds,
            timeout_seconds=settings.auth_http_timeout_seconds,
            lock_ttl_seconds=settings.cache_lock_ttl_seconds,
            lock_wait_seconds=settings.cache_lock_wait_seconds,
            lock_poll_interval_seconds=settings.cache_lock_poll_interval_seconds,
        )

    @property
    def jwks_cache(self) -> JWKSCache:
        return self._jwks_cache

    async def warm_up(self) -> None:
        """Prefetch the JWKS at service startup so the first request is fast."""

        try:
            await self._jwks_cache.get_jwks()

        except Exception as exc:  # noqa: BLE001 — startup must not hard-fail on a transient JWKS error
            logger.warning(
                "JWKS warm-up failed; will retry on first request", error=str(exc)
            )

    async def verify(
        self, token: str, *, audience: str | None = None
    ) -> dict[str, Any]:
        """Validate ``token`` against the ZITADEL JWKS and return its claims.

        ``audience`` replaces the configured audiences for this one token. Client-api checks a login's ID token this way: an ID token is made out to the application that asked for the login, not to the project.
        """

        try:
            header = jwt.get_unverified_header(token)

        except jwt.PyJWTError as exc:
            raise AuthenticationError("Malformed bearer token") from exc

        key = await self._jwks_cache.get_signing_key(header.get("kid"))
        audiences = (
            (audience,) if audience else self.settings.zitadel_accepted_audiences
        )

        try:
            claims: dict[str, Any] = jwt.decode(
                token,
                key,
                algorithms=list(SUPPORTED_ALGORITHMS),
                issuer=self.settings.zitadel_issuer_url,
                audience=list(audiences) if audiences else None,
                leeway=self.settings.token_leeway_seconds,
                options={
                    "verify_aud": bool(audiences),
                    "require": ["exp", "iat", "sub"],
                },
            )

        except jwt.PyJWTError as exc:
            raise AuthenticationError(f"Invalid bearer token: {exc}") from exc

        return claims
