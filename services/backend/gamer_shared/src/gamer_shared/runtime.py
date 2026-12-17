# gamer_shared/runtime.py

"""The shared infrastructure a single backend service holds.

A service wires nothing by hand. It subclasses the settings it needs and builds
one runtime::

    # storage_api/settings.py
    from gamer_shared.core.settings import SharedSettings


    class Settings(SharedSettings):
        library_api_url: AnyHttpUrl


    settings = Settings()

    # storage_api/runtime.py
    from storage_api.settings import settings
    from gamer_shared.runtime import ServiceRuntime


    runtime = ServiceRuntime(settings)

Everything else imports that one object::

    runtime.rate_limiter      # distributed quotas: Depends(runtime.rate_limiter.enforce(policy))
    runtime.cache             # two-tier cache (in-process + Upstash Redis)
    runtime.pubsub            # Redis pub/sub over Upstash: publish, and count a channel's subscribers
    runtime.database          # this service's MongoDB database: runtime.database.collection(name, Model)
    runtime.verifier          # inbound: verifies bearer tokens against the ZITADEL JWKS
    runtime.auth              # inbound: principals and route guards
    runtime.token_provider    # outbound: this service's own ZITADEL token
    runtime.internal_transport # outbound: authenticated calls to other services
    runtime.external_requests # outbound: third-party APIs (Real-Debrid, TMDB, ...)
    runtime.idempotency_check # explicit async check at route entry
    runtime.idempotency_store # explicit async cache publication

Inbound and outbound auth stay separate on purpose: ``auth`` proves who is
calling us, ``token_provider`` proves who we are to
somebody else. They share ``cache``, so a service holds one Redis connection
rather than one per consumer.

Components are built on first use, which keeps importing the runtime free of
network setup.
"""

from __future__ import annotations

from functools import cached_property
from typing import Any

from fastapi import Request

from gamer_shared.cache.cache_master import CacheMaster
from gamer_shared.cache.pubsub import RedisPubSub
from gamer_shared.core.settings import SharedSettings
from gamer_shared.database.mongo import MongoDatabase
from gamer_shared.dependencies.auth.authorization_dependencies import Authorizer
from gamer_shared.dependencies.auth.token_verifier import TokenVerifier
from gamer_shared.dependencies.idempotency import IdempotencyOwner, check, store
from gamer_shared.dependencies.rate_limit import RateLimiter
from gamer_shared.http.external_requests import ExternalRequests
from gamer_shared.http.internal_transport import InternalTransport
from gamer_shared.http.token_provider import TokenProvider


class ServiceRuntime:
    """Owns and connects the shared infrastructure of one service."""

    def __init__(self, settings: SharedSettings) -> None:
        self.settings = settings

    @cached_property
    def cache(self) -> CacheMaster:
        return CacheMaster(self.settings)

    @cached_property
    def pubsub(self) -> RedisPubSub:
        """Redis pub/sub over Upstash: publish, and count a channel's subscribers."""

        return RedisPubSub(self.settings)

    @cached_property
    def database(self) -> MongoDatabase:
        return MongoDatabase(self.settings)

    @cached_property
    def rate_limiter(self) -> RateLimiter:
        """Distributed quotas keyed on ``auth.get_principal``; Upstash direct, never the cache."""

        return RateLimiter(self.settings, self.auth.get_principal)

    @cached_property
    def verifier(self) -> TokenVerifier:
        return TokenVerifier(self.settings, cache=self.cache)

    @cached_property
    def auth(self) -> Authorizer:
        return Authorizer(self.settings, self.verifier)

    @cached_property
    def token_provider(self) -> TokenProvider:
        return TokenProvider(self.settings, cache=self.cache)

    @cached_property
    def internal_transport(self) -> InternalTransport:
        """Shares ``token_provider``'s client, which ``aclose`` already closes."""

        return InternalTransport(self.settings, self.token_provider)

    @cached_property
    def external_requests(self) -> ExternalRequests:
        return ExternalRequests(self.settings, self.cache)

    async def idempotency_check(
        self, request: Request
    ) -> tuple[Any | None, IdempotencyOwner | None]:
        """Return a cached value or an optional handle for best-effort publication."""

        return await check(self.cache, self.settings, request)

    async def idempotency_store(
        self, value: Any, owner: IdempotencyOwner | None
    ) -> bool:
        """Cache a successful route value; never fail route work on cache errors."""

        return await store(self.cache, self.settings, value, owner)

    async def startup(self) -> None:
        """Warm the JWKS so the first request does not pay for the fetch."""

        await self.verifier.warm_up()

    async def aclose(self) -> None:
        """Release whatever was actually built, for a FastAPI lifespan shutdown."""

        if "external_requests" in self.__dict__:
            await self.external_requests.aclose()

        if "token_provider" in self.__dict__:
            await self.token_provider.aclose()

        if "rate_limiter" in self.__dict__:
            await self.rate_limiter.aclose()

        if "pubsub" in self.__dict__:
            await self.pubsub.aclose()

        if "database" in self.__dict__:
            await self.database.aclose()

        if "cache" in self.__dict__:
            await self.cache.aclose()
