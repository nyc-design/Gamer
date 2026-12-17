"""In-process tier — TTL, LRU eviction, and instance-local single flight.

No third party to mock: ``MemoryCache`` is ``cachetools.TLRUCache`` plus an
``asyncio`` lock, so these exercise the two things this package actually adds —
the TTL semantics it configures and the lock it wraps around them.
"""

from __future__ import annotations

import asyncio

import pytest
from gamer_shared.cache.memory_cache import MemoryCache


async def test_set() -> None:
    cache = MemoryCache(max_entries=2)

    await cache.set("k", {"a": 1})

    assert await cache.get("k") == ({"a": 1}, None)

    # A non-positive TTL is a delete, not a zero-length entry: callers derive
    # TTLs from token expiry, and an already-expired token must not be cached.
    await cache.set("k", {"a": 1}, 0)

    assert await cache.get("k") == (None, None)

    # Bounded so a service that caches many scope sets cannot grow forever.
    await cache.set("a", 1)
    await cache.set("b", 2)
    await cache.get("a")
    await cache.set("c", 3)

    assert await cache.get("b") == (None, None)
    assert (await cache.get("a"), await cache.get("c")) == ((1, None), (3, None))


async def test_get() -> None:
    cache = MemoryCache()

    assert await cache.get("missing") == (None, None)

    await cache.set("k", "v", 60)

    # The remaining lifetime comes back with the value, which is what lets the
    # tier above age a copy of it without being told how long to keep it.
    assert await cache.get("k") == ("v", pytest.approx(60, abs=1))


async def test_delete() -> None:
    cache = MemoryCache()

    await cache.set("k", "v")
    await cache.delete("k")
    await cache.delete("k")  # deleting an absent key is not an error

    assert await cache.get("k") == (None, None)

    await cache.set("k", "v")
    await cache.clear()

    assert len(cache) == 0


async def test_expiry() -> None:
    cache = MemoryCache()

    await cache.set("expiring", "v", 0.01)
    await cache.set("permanent", "v")

    await asyncio.sleep(0.02)

    assert await cache.get("expiring") == (None, None)
    # Per-item TTL, so a long-lived JWKS entry sits next to a short-lived token.
    assert await cache.get("permanent") == ("v", None)


async def test_acquire_lock() -> None:
    cache = MemoryCache()

    owner = await cache.acquire_lock("k", lock_ttl_seconds=10)

    assert owner is not None
    assert await cache.acquire_lock("k", lock_ttl_seconds=10) is None

    # The lock expires on its own, so a coroutine that dies mid-refresh cannot
    # wedge the key for the life of the instance.
    assert await cache.acquire_lock("lapsing", lock_ttl_seconds=0.01) is not None
    await asyncio.sleep(0.02)
    assert await cache.acquire_lock("lapsing", lock_ttl_seconds=10) is not None

    # Reading and bidding is one critical section, which is what stops two
    # coroutines both seeing a miss and both deciding to refresh.
    await cache.set("published", {"a": 1})
    value, _, holder = await cache.get_or_acquire_lock("published", lock_ttl_seconds=10)

    assert value == {"a": 1}
    assert holder is None
    assert await cache.get_or_acquire_lock("published", lock_ttl_seconds=10) == (
        {"a": 1},
        None,
        None,
    )


async def test_release_lock() -> None:
    cache = MemoryCache()

    owner = await cache.acquire_lock("k", lock_ttl_seconds=10)
    assert owner is not None

    await cache.release_lock("k", owner)

    # Released, so the next caller gets in.
    successor = await cache.acquire_lock("k", lock_ttl_seconds=10)
    assert successor is not None

    # The previous holder must not evict its successor: that would let a third
    # coroutine in while the successor is still refreshing.
    await cache.release_lock("k", owner)

    assert await cache.acquire_lock("k", lock_ttl_seconds=10) is None


async def test_set_and_release_lock() -> None:
    cache = MemoryCache()

    owner = await cache.acquire_lock("k", lock_ttl_seconds=10)
    assert owner is not None

    await cache.set_and_release_lock("k", {"a": 1}, 60, owner)

    # Published and unlocked in one critical section, so no waiting coroutine
    # can take the lock and refetch a value that is already there.
    assert await cache.get("k") == ({"a": 1}, pytest.approx(60, abs=1))
    assert await cache.get("k:lock") == (None, None)


@pytest.mark.parametrize("ttl", [None, 60, 0, -2])
@pytest.mark.parametrize("successor_holds_lock", [False, True])
async def test_stale_owner_cannot_overwrite_or_delete(
    ttl: float | None, successor_holds_lock: bool
) -> None:
    cache = MemoryCache()
    await cache.set("k", "new")

    if successor_holds_lock:
        await cache.acquire_lock("k", owner="new", lock_ttl_seconds=60)

    await cache.set_and_release_lock("k", "old", ttl, "old")

    assert await cache.get("k") == ("new", None)
    assert (await cache.get("k:lock"))[0] == ("new" if successor_holds_lock else None)
