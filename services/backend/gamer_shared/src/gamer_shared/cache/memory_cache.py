# gamer_shared/cache/memory_cache.py

"""In-process tier — the first tier in front of Upstash Redis.

Cloud Run keeps instances warm for a while, so an in-process cache absorbs the
vast majority of lookups (service tokens, JWKS) without a network hop. It is
per-instance and disappears on cold start, which is exactly why the Redis tier
sits behind it.

Eviction and expiry come from :class:`cachetools.TLRUCache` — LRU with a
per-item time-to-use, which is what lets one cache hold a 30-minute JWKS entry
next to a 5-minute token entry. This class only adds the ``asyncio`` lock that
makes it safe to share across concurrent request handlers.

The method surface deliberately mirrors
:class:`~gamer_shared.cache.redis_cache.RedisCache` and
:class:`~gamer_shared.cache.cache_master.CacheMaster`, so ``cache.get(...)``,
``cache.memory.get(...)`` and ``cache.redis.get(...)`` all mean the same thing
at their own tier.

Owner-checked publication, release, and renewal share these result meanings:
``True`` means applied, ``False`` means ownership lost, and ``None`` means
skipped or unavailable. MemoryCache returns only bool. CacheMaster also returns
bool, using the memory result when Redis returns None; that fallback provides
only process-local coordination, not distributed exclusion.
"""

from __future__ import annotations

import asyncio
import math
import time
import uuid
from dataclasses import dataclass
from typing import Any

from cachetools import TLRUCache

DEFAULT_MAX_ENTRIES = 1024


@dataclass(slots=True)
class _Item:
    value: Any
    expires_at: float | None


def _item(value: Any, ttl_seconds: float | None) -> _Item:
    return _Item(
        value=value,
        expires_at=None if ttl_seconds is None else time.monotonic() + ttl_seconds,
    )


def _time_to_use(_key: str, item: _Item, _now: float) -> float:
    return math.inf if item.expires_at is None else item.expires_at


def _entry(item: _Item | None) -> tuple[Any | None, float | None]:
    """An entry as the tiers report it: the value, and how long it has left.

    The remaining lifetime is what lets :class:`~gamer_shared.cache.cache_master.CacheMaster`
    age a backfilled copy on the tier it came from rather than restarting the
    clock, so a warm instance cannot serve an entry the shared tier has already
    dropped.
    """

    if item is None:
        return None, None

    if item.expires_at is None:
        return item.value, None

    return item.value, max(item.expires_at - time.monotonic(), 0.0)


def _lock_key(key: str) -> str:
    """Where the single-flight lock for ``key`` lives.

    Kept next to its only user and matched byte for byte by the Redis tier, so
    both tiers lock the same name for the same artifact.
    """

    return f"{key}:lock"


class MemoryCache:
    """Async-safe TTL + LRU cache."""

    def __init__(self, *, max_entries: int = DEFAULT_MAX_ENTRIES) -> None:
        self._entries: TLRUCache[str, _Item] = TLRUCache(
            maxsize=max_entries, ttu=_time_to_use, timer=time.monotonic
        )
        self._lock = asyncio.Lock()

    # ---------------------------------------------------------------- values

    async def get(self, key: str) -> tuple[Any | None, float | None]:
        """The value and its remaining lifetime, or ``(None, None)`` on a miss."""

        async with self._lock:
            return _entry(self._entries.get(key))

    async def set(self, key: str, value: Any, ttl_seconds: float | None = None) -> None:
        if ttl_seconds is not None and ttl_seconds <= 0:
            await self.delete(key)

            return

        async with self._lock:
            self._entries[key] = _item(value, ttl_seconds)

    async def delete(self, key: str) -> None:
        async with self._lock:
            self._entries.pop(key, None)

    async def clear(self) -> None:
        """Drop every entry in this process.

        Memory-only on purpose: the Redis tier is shared by every service, so
        there is no equivalent that would be safe to expose here.
        """

        async with self._lock:
            self._entries.clear()

    # ----------------------------------------------------------------- locks

    async def acquire_lock(
        self, key: str, *, lock_ttl_seconds: float, owner: str | None = None
    ) -> str | None:
        """Claim the in-process right to refresh ``key``.

        This only coordinates coroutines inside one Cloud Run instance — the
        cross-instance lock is the Redis one. It sits in front of it so a
        burst of concurrent handlers in the same process costs a single Redis
        round trip rather than one each.
        """

        owner = owner or uuid.uuid4().hex

        async with self._lock:
            if self._entries.get(_lock_key(key)) is not None:
                return None

            self._entries[_lock_key(key)] = _item(owner, lock_ttl_seconds)

        return owner

    async def release_lock(self, key: str, owner: str) -> bool:
        """Release the lock, but only if we still own it."""

        async with self._lock:
            return self._release_lock(key, owner)

    def _release_lock(self, key: str, owner: str) -> bool:
        item = self._entries.get(_lock_key(key))

        if item is not None and item.value == owner:
            self._entries.pop(_lock_key(key), None)

            return True

        return False

    async def renew_lock(
        self, key: str, owner: str, *, lock_ttl_seconds: float
    ) -> bool:
        """Extend a live owned lock; False means ownership was lost."""

        async with self._lock:
            lock = self._entries.get(_lock_key(key))

            if lock is None or lock.value != owner:
                return False

            self._entries[_lock_key(key)] = _item(owner, lock_ttl_seconds)

            return True

    async def get_or_acquire_lock(
        self, key: str, *, lock_ttl_seconds: float, owner: str | None = None
    ) -> tuple[Any | None, float | None, str | None]:
        """Read ``key`` and bid for its lock without releasing the cache lock.

        The Redis tier does this to save a round trip; here it is a single
        critical section instead of two, which is what stops two coroutines
        from both reading a miss and both deciding to refresh.

        A hit returns no owner and leaves any existing lock untouched. Only
        a miss bids for the lock.
        """

        owner = owner or uuid.uuid4().hex

        async with self._lock:
            value, ttl = _entry(self._entries.get(key))

            if value is not None:
                return value, ttl, None

            if self._entries.get(_lock_key(key)) is not None:
                return value, ttl, None

            self._entries[_lock_key(key)] = _item(owner, lock_ttl_seconds)

        return value, ttl, owner

    async def set_and_release_lock(
        self, key: str, value: Any, ttl_seconds: float | None, owner: str
    ) -> bool:
        """Publish ``value`` and hand the lock back, in that order.

        True means published; False means ownership was lost. Releasing first
        would let a waiter refetch something we are about to write anyway.
        """

        async with self._lock:
            lock = self._entries.get(_lock_key(key))

            if lock is None or lock.value != owner:
                return False

            if ttl_seconds is not None and ttl_seconds <= 0:
                self._entries.pop(key, None)

            else:
                self._entries[key] = _item(value, ttl_seconds)

            self._release_lock(key, owner)

            return True

    # ------------------------------------------------------------- lifecycle

    async def aclose(self) -> None:
        """No resources to release — defined so the tiers stay interchangeable."""

        await self.clear()

    def __len__(self) -> int:
        self._entries.expire()

        return len(self._entries)
