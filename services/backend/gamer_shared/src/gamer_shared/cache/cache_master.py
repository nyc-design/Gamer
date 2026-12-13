# gamer_shared/cache/cache_master.py

"""The cache every service talks to: in-process first, Upstash Redis second.

    memory hit  ──► return
    memory miss ──► redis hit ──► backfill memory ──► return
    both miss   ──► take the single-flight lock
                    ├─ won  ──► fetch from the origin and write through
                    └─ lost ──► wait for the winner's write to land in Redis,
                                 or take over if its lock lapses

:class:`CacheMaster` owns the combination. Every method on it reads memory
before Redis and writes memory *and* Redis, so callers never have to think
about which tier answered. The two tiers stay reachable for the rare caller
that means one specific tier:

    await cache.get("k")           # memory, then redis
    await cache.memory.get("k")    # this instance only
    await cache.redis.get("k")     # the shared tier only

The method names are the same at all three levels
(:class:`~gamer_shared.cache.memory_cache.MemoryCache`,
:class:`~gamer_shared.cache.redis_cache.RedisCache`, and this class),
so moving a call between them changes the reach, never the meaning.

Values marked sensitive (``encrypt=True`` / ``encrypted=True``) are encrypted
on the way into Redis and decrypted on the way out — see
:mod:`gamer_shared.cache.encryption`. The in-process tier holds plaintext,
which is no worse than the process already holding the credential it is using.

Every service builds one of these at boot (``ServiceRuntime`` does it) and
shares it between the service token provider and the JWKS cache.

Owner-checked publication, release, and renewal share these result meanings:
``True`` means applied, ``False`` means ownership lost, and ``None`` means
skipped or unavailable. MemoryCache returns only bool. CacheMaster also returns
bool, using the memory result when Redis returns None; that fallback provides
only process-local coordination, not distributed exclusion.
"""

from __future__ import annotations

import asyncio
import time
import uuid
from typing import Any

from gamer_shared.cache.memory_cache import MemoryCache
from gamer_shared.cache.redis_cache import RedisCache, create_redis_cache
from gamer_shared.core.settings import SharedSettings


class CacheMaster:
    """In-process cache fronting the shared Redis cache.

    Built from settings (``CacheMaster(settings)``), which falls back to the
    in-process tier alone when Upstash is not configured. Either tier can be
    passed in instead, which is how tests substitute a fake Redis.
    """

    def __init__(
        self,
        settings: SharedSettings | None = None,
        *,
        memory: MemoryCache | None = None,
        redis: RedisCache | None = None,
    ) -> None:
        self.memory = memory if memory is not None else MemoryCache()
        self.redis = (
            redis
            if redis is not None
            else (
                create_redis_cache(settings)
                if settings is not None
                else RedisCache(None)
            )
        )

    @property
    def redis_enabled(self) -> bool:
        return self.redis.enabled

    @property
    def encryption_enabled(self) -> bool:
        return self.redis.encryption_enabled

    # ---------------------------------------------------------------- values

    async def get(
        self, key: str, *, encrypted: bool = False
    ) -> tuple[Any | None, float | None]:
        """Read memory, then Redis, backfilling memory on a Redis hit.

        Both tiers report how long they will keep what they returned, so the
        backfilled copy inherits the shared tier's remaining lifetime instead
        of restarting the clock. Callers never supply a TTL to read a key: an
        entry cannot outlive in this process what it has left in Redis.
        """

        value, ttl_seconds = await self.memory.get(key)

        if value is not None:
            return value, ttl_seconds

        value, ttl_seconds = await self.redis.get(key, encrypted=encrypted)

        if value is not None:
            await self.memory.set(key, value, ttl_seconds)

        return value, ttl_seconds

    async def set(
        self,
        key: str,
        value: Any,
        ttl_seconds: float | None = None,
        *,
        encrypt: bool = False,
    ) -> None:
        """Write both tiers with the same lifetime."""

        await self.memory.set(key, value, ttl_seconds)
        await self.redis.set(
            key,
            value,
            None if ttl_seconds is None else int(ttl_seconds),
            encrypt=encrypt,
        )

    async def delete(self, key: str) -> None:
        """Drop the key from both tiers."""

        await self.memory.delete(key)
        await self.redis.delete(key)

    # ---------------------------------------------------------- single flight

    async def acquire_lock(
        self, key: str, *, lock_ttl_seconds: float, owner: str | None = None
    ) -> str | None:
        """Claim the right to refresh ``key``. ``None`` means someone else has it.

        Memory first: a burst of concurrent handlers inside one Cloud Run
        instance settles locally and spends a single Redis round trip between
        them rather than one each. Losing the Redis bid hands the local lock
        straight back, so the loser is not left blocking its own instance.
        """

        owner = owner or uuid.uuid4().hex

        if (
            await self.memory.acquire_lock(
                key, lock_ttl_seconds=lock_ttl_seconds, owner=owner
            )
            is None
        ):
            return None

        if (
            await self.redis.acquire_lock(
                key, lock_ttl_seconds=lock_ttl_seconds, owner=owner
            )
            is None
        ):
            await self.memory.release_lock(key, owner)

            return None

        return owner

    async def release_lock(self, key: str, owner: str) -> bool:
        """Release both tiers; use the local result only if Redis is unavailable."""

        local = await self.memory.release_lock(key, owner)
        shared = await self.redis.release_lock(key, owner)

        return local if shared is None else shared

    async def renew_lock(
        self, key: str, owner: str, *, lock_ttl_seconds: float
    ) -> bool:
        """Renew owned leases, falling back locally on outage, not ownership loss.

        A local success during an outage does not guarantee cross-process
        exclusion. Neither tier recreates an expired or successor-owned lock.
        """

        shared = await self.redis.renew_lock(
            key, owner, lock_ttl_seconds=lock_ttl_seconds
        )

        if shared is False:
            await self.memory.release_lock(key, owner)

            return False

        local = await self.memory.renew_lock(
            key, owner, lock_ttl_seconds=lock_ttl_seconds
        )

        return local if shared is None else shared

    async def get_or_acquire_lock(
        self,
        key: str,
        *,
        lock_ttl_seconds: float,
        encrypted: bool = False,
        owner: str | None = None,
    ) -> tuple[Any | None, float | None, str | None]:
        """Read ``key`` and bid for its lock in one pass over both tiers.

        The tiers are consulted in the usual order, so a memory hit costs
        nothing and a memory miss costs the one atomic Redis round trip.
        On a miss, the caller may hold the lock at both tiers, or only locally
        during a Redis outage. Hits return no owner and preserve existing locks.

        A Redis hit backfills memory on the shared tier's remaining lifetime,
        exactly as ``get`` does.
        """

        owner = owner or uuid.uuid4().hex

        value, ttl_seconds, held = await self.memory.get_or_acquire_lock(
            key, lock_ttl_seconds=lock_ttl_seconds, owner=owner
        )

        if value is not None:
            return value, ttl_seconds, None

        if held is None:
            # Another coroutine in this process is already refreshing the key;
            # no point spending a Redis round trip to find that out again.
            return None, None, None

        value, ttl_seconds, held = await self.redis.get_or_acquire_lock(
            key, lock_ttl_seconds=lock_ttl_seconds, encrypted=encrypted, owner=owner
        )

        if value is not None:
            await self.memory.release_lock(key, owner)

            await self.memory.set(key, value, ttl_seconds)

            return value, ttl_seconds, None

        if held is None:
            await self.memory.release_lock(key, owner)

        return None, None, held

    async def set_and_release_lock(
        self,
        key: str,
        value: Any,
        ttl_seconds: float | None,
        owner: str,
        *,
        encrypt: bool = False,
    ) -> bool:
        """Publish and unlock; return whether an owned publication succeeded.

        Redis rejection is False, never a local fallback. Unavailable/skipped
        Redis uses the local result and does not promise distributed safety.

        This is the other half of ``get_or_acquire_lock``: win the lock, call
        the origin, then publish and unlock in one step — one Redis round trip
        instead of two, and no window in which the lock is free but the value
        is not yet there for the waiters to find.
        """

        published = await self.redis.set_and_release_lock(
            key,
            value,
            None if ttl_seconds is None else int(ttl_seconds),
            owner,
            encrypt=encrypt,
        )

        if published is False:
            await self.memory.release_lock(key, owner)

            return False

        local = await self.memory.set_and_release_lock(key, value, ttl_seconds, owner)

        return local if published is None else published

    async def wait_or_claim(
        self,
        key: str,
        *,
        timeout_seconds: float,
        poll_interval_seconds: float,
        lock_ttl_seconds: float,
        encrypted: bool = False,
    ) -> tuple[Any | None, float | None, str | None]:
        """Wait for the lock holder's write, or take over an abandoned lock.

        Returns ``(value, ttl, None)`` once the holder publishes,
        ``(None, None, owner)`` when its lock lapsed and we claimed it — which
        is what happens when the holder crashed or its Cloud Run instance was
        reaped mid-fetch — and ``(None, None, None)`` when the wait ran out
        with the holder still working.

        Each tick is a full two-tier bid, so a holder in *this* process that
        publishes to memory is seen just as readily as one on another instance
        publishing through Redis.
        """

        deadline = time.monotonic() + timeout_seconds

        while True:
            value, ttl_seconds, owner = await self.get_or_acquire_lock(
                key, lock_ttl_seconds=lock_ttl_seconds, encrypted=encrypted
            )

            if value is not None:
                return value, ttl_seconds, None

            if owner is not None:
                return None, None, owner

            if time.monotonic() + poll_interval_seconds > deadline:
                return None, None, None

            await asyncio.sleep(poll_interval_seconds)

    # ------------------------------------------------------------- lifecycle

    async def aclose(self) -> None:
        await self.memory.aclose()
        await self.redis.aclose()
