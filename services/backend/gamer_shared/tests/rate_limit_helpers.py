from __future__ import annotations

import math
from typing import Any, cast

from gamer_shared.core.settings import SharedSettings
from gamer_shared.dependencies.auth.principals import BasePrincipal
from gamer_shared.dependencies.rate_limit import PrincipalDependency, RateLimiter
from upstash_ratelimit import SlidingWindow
from upstash_redis.asyncio import Redis

SETTINGS = SharedSettings(CACHE_NAMESPACE="gamer:test")
RATE_LIMIT_PREFIX = SETTINGS.rate_limit_key_prefix


class FakeRedis:
    """Minimal in-memory stand-in for the Upstash async client.

    ``eval`` covers the sliding-window counter ``upstash-ratelimit`` issues.
    """

    def __init__(self, *, fail: bool = False) -> None:
        self.store: dict[str, str] = {}
        self.evals: list[str] = []
        self.fail = fail

    async def close(self) -> None:
        return None

    async def eval(
        self, script: str, keys: list[str] | None = None, args: list[Any] | None = None
    ) -> Any:
        if self.fail:
            raise RuntimeError("redis unavailable")

        self.evals.append(script)

        if script == SlidingWindow.SCRIPT:
            return self._sliding_window(keys or [], args or [])

        raise AssertionError(f"unexpected script {script!r}")

    def _sliding_window(self, keys: list[str], args: list[Any]) -> int:
        """Weighted count across this window and the last, as the script does.

        Returns the remaining allowance, or ``-1`` once the weighted total has
        reached the limit -- the sentinel the SDK reads as "rejected".
        """

        current_key, previous_key = keys[0], keys[1]
        tokens, now, window, increment = (int(arg) for arg in args[:4])

        in_current = int(self.store.get(current_key, "0"))
        in_previous = math.floor(
            (1 - (now % window) / window) * int(self.store.get(previous_key, "0"))
        )

        if in_current + in_previous >= tokens:
            return -1

        in_current += increment
        self.store[current_key] = str(in_current)

        return tokens - (in_current + in_previous)


async def anonymous_principal() -> BasePrincipal:
    """Stand-in for runtime.auth.get_principal where a test supplies none."""

    raise AssertionError("test did not expect the principal dependency to run")


def fake_rate_limiter(
    redis: FakeRedis | None, *, get_principal: PrincipalDependency = anonymous_principal
) -> RateLimiter:
    """A limiter counting against the fake, or against nothing when ``redis`` is None."""

    limiter = RateLimiter(SETTINGS, get_principal)
    limiter._client = cast(Redis, redis) if redis is not None else None  # pyright: ignore[reportPrivateUsage]

    return limiter
