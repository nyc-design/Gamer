# gamer_shared/dependencies/rate_limit.py

"""Opt-in distributed quotas for FastAPI routes.

:class:`RateLimiter` is the object a service holds (as ``runtime.rate_limiter``).
Like ``runtime.auth`` it is the factory for route dependencies::

    SEARCH = RateLimitPolicy(name="search", max_requests=30, window_seconds=60)

    @router.get("/search", dependencies=[Depends(runtime.rate_limiter.enforce(SEARCH))])
    async def search(...):
        ...

The limit is keyed on ``principal.actor_key`` from ``runtime.auth.get_principal``
— the same dependency every auth guard is built on, so FastAPI verifies the
token once however many guards a route stacks. ``principal_dependency`` swaps in
a narrower guard (``runtime.auth.require_permission(...)``); ``identify`` keys
on the request instead and needs no caller at all — an unauthenticated route
passes ``identify=request_identifier`` and is counted per ASGI peer.

Counting is a sliding window in Upstash. Without Upstash, or when it fails, the
request is admitted uncounted: a limiter outage must not become an API outage,
and a per-instance tally would multiply the limit by the instance count.
"""

from __future__ import annotations

import math
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from fastapi import Depends, HTTPException, Request, Response, status
from upstash_ratelimit import SlidingWindow
from upstash_ratelimit.asyncio import Ratelimit

from gamer_shared.cache.redis_cache import create_redis_client
from gamer_shared.core.logging import get_logger
from gamer_shared.core.settings import SharedSettings
from gamer_shared.dependencies.auth.principals import BasePrincipal

logger = get_logger(__name__)

# BasePrincipal, not ServicePrincipal: client-api limits its routes per signed-in user, with a principal class of its own.
PrincipalDependency = Callable[..., Awaitable[BasePrincipal]]
RateLimitDependency = Callable[..., Awaitable["RateLimitDecision | None"]]


@dataclass(frozen=True, slots=True, kw_only=True)
class RateLimitPolicy:
    """One route family's ceiling; ``name`` is its bucket within the service.

    ``cost`` is what one request spends, so a route that fans out to several
    provider calls can charge accordingly rather than needing its own policy.
    """

    name: str
    max_requests: int
    window_seconds: int
    cost: int = 1


@dataclass(frozen=True, slots=True)
class RateLimitDecision:
    """A counted request, and what to tell the caller about its quota."""

    allowed: bool
    limit: int
    remaining: int
    reset_at: float

    def retry_after_seconds(self) -> int:
        # Never zero: an immediate retry lands in the same closed window, which
        # is how a rejected client turns into a busy loop.
        return max(1, math.ceil(self.reset_at - time.time()))

    def headers(self) -> dict[str, str]:
        """The IETF draft ``RateLimit-*`` headers."""

        return {
            "RateLimit-Limit": str(self.limit),
            "RateLimit-Remaining": str(self.remaining),
            "RateLimit-Reset": str(self.retry_after_seconds()),
        }


class RateLimiter:
    """Builds rate-limit route dependencies and counts them in Upstash."""

    def __init__(
        self, settings: SharedSettings, get_principal: PrincipalDependency
    ) -> None:
        self.get_principal = get_principal
        self._client = create_redis_client(settings)
        self._key_prefix = settings.rate_limit_key_prefix
        self._limiters: dict[RateLimitPolicy, Ratelimit] = {}

    def enforce(
        self,
        policy: RateLimitPolicy,
        *,
        principal_dependency: PrincipalDependency | None = None,
        identify: Callable[[Request], str] | None = None,
    ) -> RateLimitDependency:
        """Guard a route with ``policy``, keyed on the authenticated caller.

        ``principal_dependency`` narrows the caller (a ``runtime.auth`` guard);
        its 401/403 wins and spends no quota. ``identify`` keys on the request
        instead — per provider, per resource, or ``request_identifier`` for an
        unauthenticated route — and resolves no principal at all.

        Quota headers land on FastAPI's injected response and on the 429.
        Endpoints returning their own ``Response`` must copy
        ``decision.headers()`` onto it themselves.
        """

        if identify is not None:

            async def enforce_rate_limit(
                request: Request, response: Response
            ) -> RateLimitDecision | None:
                return await self._enforce(policy, identify(request), response)

            return enforce_rate_limit

        get_principal = principal_dependency or self.get_principal

        async def enforce_rate_limit_for_principal(
            response: Response, principal: BasePrincipal = Depends(get_principal)
        ) -> RateLimitDecision | None:
            return await self._enforce(policy, principal.actor_key, response)

        return enforce_rate_limit_for_principal

    async def _enforce(
        self, policy: RateLimitPolicy, identifier: str, response: Response
    ) -> RateLimitDecision | None:
        decision = await self.limit(policy, identifier)

        if decision is None:
            return None

        response.headers.update(decision.headers())

        if not decision.allowed:
            logger.info(
                "Rate limit exceeded", policy=policy.name, identifier=identifier
            )

            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded",
                headers={
                    **decision.headers(),
                    "Retry-After": str(decision.retry_after_seconds()),
                },
            )

        return decision

    async def limit(
        self, policy: RateLimitPolicy, identifier: str
    ) -> RateLimitDecision | None:
        """Spend ``policy.cost`` against ``identifier``; ``None`` when nothing was counted."""

        if self._client is None:
            return None

        # Built once per policy: Ratelimit's constructor appends to the client's
        # telemetry header, so a per-request instance would grow it unbounded.
        limiter = self._limiters.get(policy)

        if limiter is None:
            window = SlidingWindow(
                max_requests=policy.max_requests, window=policy.window_seconds, unit="s"
            )
            limiter = self._limiters[policy] = Ratelimit(
                redis=self._client,
                limiter=window,
                prefix=f"{self._key_prefix}:{policy.name}",
            )

        try:
            response = await limiter.limit(identifier, rate=policy.cost)

        except Exception as exc:  # noqa: BLE001 — admit uncounted rather than fail the route
            logger.warning(
                "Rate limit check failed", policy=policy.name, error=str(exc)
            )

            return None

        return RateLimitDecision(
            allowed=response.allowed,
            limit=response.limit,
            remaining=response.remaining,
            reset_at=response.reset,
        )

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.close()


def request_identifier(request: Request) -> str:
    """The ASGI peer; raw identity and forwarding headers are caller-controlled.

    Configure trusted proxy handling at the server rather than reading
    ``X-Forwarded-For`` here.
    """

    return f"ip:{request.client.host if request.client else 'unknown'}"
