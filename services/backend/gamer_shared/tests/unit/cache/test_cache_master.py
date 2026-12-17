"""The combined cache: memory first, Redis second, and single flight across both.

Unit scope: the Redis tier runs against the in-memory fake from
``tests/helpers.py``, so what is under test is the *combination* — which tier
is consulted, in what order, and what each write leaves behind.
"""

from __future__ import annotations

import asyncio

import pytest
from gamer_shared.cache.cache_master import CacheMaster
from gamer_shared.cache.memory_cache import MemoryCache
from gamer_shared.core.settings import SharedSettings

from tests.helpers import FakeRedis, fake_redis_cache


def _cache(redis: FakeRedis | None = None) -> CacheMaster:
    return CacheMaster(
        memory=MemoryCache(),
        redis=fake_redis_cache(
            redis if redis is not None else FakeRedis(), namespace="gamer"
        ),
    )


async def test_set() -> None:
    redis = FakeRedis()
    cache = _cache(redis)

    await cache.set("k", {"a": 1}, 60)

    # Both tiers, so the next instance to cold-start reuses this write.
    assert await cache.memory.get("k") == ({"a": 1}, pytest.approx(60, abs=1))
    assert await cache.redis.get("k") == ({"a": 1}, 60)


async def test_get() -> None:
    redis = FakeRedis()
    cache = _cache(redis)

    assert await cache.get("k") == (None, None)

    await cache.set("k", {"a": 1}, 60)
    redis.pipelines = 0

    # Memory answers first, so a warm instance costs no HTTP request at all.
    assert await cache.get("k") == ({"a": 1}, pytest.approx(60, abs=1))
    assert redis.pipelines == 0

    # A cold instance is served by Redis, which also reports how long the entry
    # has left; the backfilled local copy inherits that rather than restarting
    # the clock, so it cannot outlive the shared one it was copied from.
    cold = _cache(redis)

    assert await cold.get("k") == ({"a": 1}, 60)
    assert await cold.memory.get("k") == ({"a": 1}, pytest.approx(60, abs=1))


async def test_delete() -> None:
    cache = _cache()

    await cache.set("k", "v", 60)
    await cache.delete("k")

    assert (await cache.memory.get("k"), await cache.redis.get("k")) == (
        (None, None),
        (None, None),
    )


async def test_expiry() -> None:
    redis = FakeRedis()
    cache = _cache(redis)

    await cache.set("k", "v", 60)

    assert redis.ttls["gamer:k"] == 60

    # When the local copy ages out, the shared one is still there to serve it.
    await cache.memory.set("k", "v", 0.02)
    await asyncio.sleep(0.03)

    assert await cache.memory.get("k") == (None, None)
    assert await cache.get("k") == ("v", 60)


async def test_acquire_lock() -> None:
    redis = FakeRedis()
    cache = _cache(redis)

    owner = await cache.acquire_lock("k", lock_ttl_seconds=10)

    assert owner is not None
    assert redis.store["gamer:k:lock"] == owner

    # Memory is locked first, so a burst of handlers inside one instance costs
    # Redis a single lock bid between them rather than one each.
    redis.sets.clear()
    owners = await asyncio.gather(
        *(cache.acquire_lock("k", lock_ttl_seconds=10) for _ in range(50))
    )

    assert owners == [None] * 50
    assert redis.sets == []

    # Losing the Redis bid hands the local lock back, or this instance would be
    # locked out of its own key until the TTL lapsed.
    contender = _cache(redis)

    assert await contender.acquire_lock("k", lock_ttl_seconds=10) is None
    assert await contender.memory.get("k:lock") == (None, None)


async def test_release_lock() -> None:
    redis = FakeRedis()
    cache = _cache(redis)

    owner = await cache.acquire_lock("k", lock_ttl_seconds=10)
    assert owner is not None

    await cache.release_lock("k", owner)

    assert await cache.memory.get("k:lock") == (None, None)
    assert "gamer:k:lock" not in redis.store
    assert await cache.acquire_lock("k", lock_ttl_seconds=10) is not None


async def test_get_or_acquire_lock() -> None:
    redis = FakeRedis()
    cache = _cache(redis)

    # Free at both tiers: the caller is left holding both locks and goes to the
    # origin.
    value, _, owner = await cache.get_or_acquire_lock("k", lock_ttl_seconds=10)

    assert value is None
    assert await cache.memory.get("k:lock") == (owner, pytest.approx(10, abs=1))
    assert redis.store["gamer:k:lock"] == owner

    await cache.release_lock("k", str(owner))

    # Redis already published while we were away: no lock is left behind at
    # either tier, even though the bid goes out unconditionally, and the value
    # lands in memory on the shared tier's remaining lifetime.
    await cache.redis.set("k", {"a": 1}, 60)

    assert await cache.get_or_acquire_lock("k", lock_ttl_seconds=10) == (
        {"a": 1},
        60,
        None,
    )
    assert await cache.memory.get("k") == ({"a": 1}, pytest.approx(60, abs=1))
    assert await cache.memory.get("k:lock") == (None, None)
    assert "gamer:k:lock" not in redis.store

    # Another instance is minting: neither tier is left locked here, or this
    # instance would block itself for the life of the lock TTL.
    redis.store["gamer:k:lock"] = "another-instance"
    await cache.delete("k")

    assert await cache.get_or_acquire_lock("k", lock_ttl_seconds=10) == (
        None,
        None,
        None,
    )
    assert await cache.memory.get("k:lock") == (None, None)

    # Another coroutine in *this* process is minting: settled locally, without
    # spending a round trip to find out.
    await cache.memory.acquire_lock("local", lock_ttl_seconds=10)
    redis.pipelines = 0

    assert await cache.get_or_acquire_lock("local", lock_ttl_seconds=10) == (
        None,
        None,
        None,
    )
    assert redis.pipelines == 0


async def test_set_and_release_lock() -> None:
    redis = FakeRedis()
    cache = _cache(redis)

    owner = await cache.acquire_lock("k", lock_ttl_seconds=10)
    assert owner is not None

    await cache.set_and_release_lock("k", {"a": 1}, 60, owner)

    # Published at both tiers and unlocked at both, which is the whole of what
    # a single-flight holder has to do once the origin answers.
    assert await cache.memory.get("k") == ({"a": 1}, pytest.approx(60, abs=1))
    assert await cache.redis.get("k") == ({"a": 1}, 60)
    assert await cache.memory.get("k:lock") == (None, None)
    assert "gamer:k:lock" not in redis.store

    # A lock we no longer own is left alone: its next holder is mid-fetch and
    # deleting it would let a third instance in alongside them.
    await cache.acquire_lock("k", lock_ttl_seconds=10)
    await cache.set_and_release_lock("k", {"a": 2}, 60, "a-lock-we-lost")

    assert "gamer:k:lock" in redis.store


async def test_cache_master_from_settings() -> None:
    # Upstash unconfigured is a supported deployment, not an error: local dev
    # and a boot during an Upstash outage both land here and still cache.
    cache = CacheMaster(SharedSettings())

    assert cache.redis_enabled is False

    await cache.set("k", "v", 60)

    assert await cache.get("k") == ("v", pytest.approx(60, abs=1))
    # Nothing to coordinate through, so callers are sent to the origin rather
    # than blocked by a cache that is not there.
    assert await cache.acquire_lock("k", lock_ttl_seconds=10) is not None


async def test_wait_or_claim() -> None:
    redis = FakeRedis()
    cache = _cache(redis)
    redis.store["gamer:k:lock"] = "an-instance-that-is-minting"

    # Held and still working: give up rather than pile onto an origin that is
    # evidently already busy.
    assert await cache.wait_or_claim(
        "k", timeout_seconds=0.05, poll_interval_seconds=0.01, lock_ttl_seconds=10
    ) == (None, None, None)

    async def publish() -> None:
        await asyncio.sleep(0.02)
        await cache.redis.set("k", {"a": 1}, 60)

    task = asyncio.create_task(publish())
    value, ttl, owner = await cache.wait_or_claim(
        "k", timeout_seconds=1.0, poll_interval_seconds=0.01, lock_ttl_seconds=10
    )
    await task

    assert (value, ttl, owner) == ({"a": 1}, 60, None)
    # The write was produced by another instance, so this one only has it in
    # memory because the wait put it there.
    assert await cache.memory.get("k") == ({"a": 1}, pytest.approx(60, abs=1))

    # A holder that died mid-fetch only stalls the others until its lock TTL
    # lapses; whoever claims it next mints on everyone's behalf.
    del redis.store["gamer:k"]
    await cache.memory.delete("k")
    redis.store["gamer:k:lock"] = "an-instance-that-died"

    async def lapse() -> None:
        await asyncio.sleep(0.02)
        del redis.store["gamer:k:lock"]

    task = asyncio.create_task(lapse())
    value, _, owner = await cache.wait_or_claim(
        "k", timeout_seconds=1.0, poll_interval_seconds=0.01, lock_ttl_seconds=10
    )
    await task

    assert value is None
    assert redis.store["gamer:k:lock"] == owner


async def test_empty_memory_injection_preserves_identity_and_capacity() -> None:
    memory = MemoryCache(max_entries=1)
    cache = CacheMaster(memory=memory)

    assert cache.memory is memory
    await cache.set("a", 1)
    await cache.set("b", 2)
    assert await memory.get("a") == (None, None)
    assert await memory.get("b") == (2, None)


@pytest.mark.parametrize("ttl", [0, -2])
@pytest.mark.parametrize("claim", [False, True])
async def test_expiring_redis_value_is_not_backfilled(ttl: int, claim: bool) -> None:
    redis = FakeRedis()
    cache = _cache(redis)
    redis.store["gamer:k"] = '"old"'
    redis.ttls["gamer:k"] = ttl

    result = (
        await cache.get_or_acquire_lock("k", lock_ttl_seconds=10)
        if claim
        else await cache.get("k")
    )

    assert result[:2] == (None, None)
    assert await cache.memory.get("k") == (None, None)


@pytest.mark.parametrize("successor_holds_lock", [False, True])
async def test_redis_rejected_owner_does_not_pollute_memory(
    successor_holds_lock: bool,
) -> None:
    redis = FakeRedis()
    cache = _cache(redis)
    await cache.acquire_lock("k", owner="old", lock_ttl_seconds=60)
    await cache.redis.release_lock("k", "old")
    await cache.redis.set("k", "new", 60)

    if successor_holds_lock:
        await cache.redis.acquire_lock("k", owner="new", lock_ttl_seconds=60)

    await cache.set_and_release_lock("k", "old", 60, "old")

    assert await cache.memory.get("k") == (None, None)
    assert await cache.memory.get("k:lock") == (None, None)
    assert await cache.get("k") == ("new", 60)


@pytest.mark.parametrize("configured", [False, True])
async def test_publication_retains_memory_when_redis_unavailable(
    configured: bool,
) -> None:
    cache = (
        CacheMaster(redis=fake_redis_cache(FakeRedis(fail=True)))
        if configured
        else CacheMaster()
    )
    owner = await cache.acquire_lock("k", lock_ttl_seconds=60)
    assert owner is not None

    await cache.set_and_release_lock("k", "123", 60, owner)

    assert await cache.memory.get("k") == ("123", pytest.approx(60, abs=1))
