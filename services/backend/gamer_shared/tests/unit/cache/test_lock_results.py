"""Owner-checked result parity and best-effort local fallback."""

import pytest
from gamer_shared.cache.cache_master import CacheMaster
from gamer_shared.cache.memory_cache import MemoryCache
from gamer_shared.cache.redis_cache import RedisCache

from tests.helpers import FakeRedis, fake_redis_cache, make_cache_master


@pytest.mark.parametrize(
    "factory", [MemoryCache, CacheMaster, lambda: fake_redis_cache(FakeRedis())]
)
async def test_owner_checked_results(factory):
    cache = factory()
    assert await cache.renew_lock("k", "missing", lock_ttl_seconds=10) is False
    assert await cache.release_lock("k", "missing") is False
    assert await cache.set_and_release_lock("k", "stale", 60, "missing") is False
    owner = await cache.acquire_lock("k", lock_ttl_seconds=10)
    assert owner
    assert await cache.renew_lock("k", "wrong", lock_ttl_seconds=30) is False
    assert await cache.renew_lock("k", owner, lock_ttl_seconds=30) is True
    assert await cache.release_lock("k", "wrong") is False
    assert await cache.set_and_release_lock("k", "stale", 60, "wrong") is False
    assert await cache.set_and_release_lock("k", "fresh", 60, owner) is True
    assert await cache.set_and_release_lock("k", "stale", 60, owner) is False
    assert (await cache.get("k"))[0] == "fresh"
    owner = await cache.acquire_lock("k", lock_ttl_seconds=10)
    assert await cache.release_lock("k", owner) is True
    assert await cache.release_lock("k", owner) is False


@pytest.mark.parametrize(
    "cache", [RedisCache(None), fake_redis_cache(FakeRedis(fail=True))]
)
async def test_redis_unavailable_results_are_unknown(cache):
    assert await cache.renew_lock("k", "owner", lock_ttl_seconds=10) is None
    assert await cache.release_lock("k", "owner") is None
    assert await cache.set_and_release_lock("k", "value", 60, "owner") is None


async def test_outage_uses_memory_without_fabricating_ownership():
    cache = make_cache_master(FakeRedis(fail=True))
    _, _, owner = await cache.get_or_acquire_lock("k", lock_ttl_seconds=10)
    assert owner
    assert await cache.renew_lock("k", owner, lock_ttl_seconds=20) is True
    assert await cache.set_and_release_lock("k", "local", 60, owner) is True
    assert (await cache.get("k"))[0] == "local"
    assert await cache.renew_lock("k", owner, lock_ttl_seconds=20) is False
    assert await cache.release_lock("k", owner) is False
    assert await cache.set_and_release_lock("k", "stale", 60, owner) is False


async def test_master_rejects_redis_successor_even_with_local_lock():
    redis = FakeRedis()
    cache = make_cache_master(redis)
    owner = await cache.acquire_lock("k", lock_ttl_seconds=10)
    redis.store["gamer:k:lock"] = "successor"
    assert await cache.set_and_release_lock("k", "stale", 60, owner) is False
    assert (await cache.memory.get("k"))[0] is None
    assert redis.store["gamer:k:lock"] == "successor"
    assert await cache.memory.acquire_lock("k", lock_ttl_seconds=10, owner=owner)
    assert await cache.renew_lock("k", owner, lock_ttl_seconds=50) is False
    assert (await cache.memory.get("k:lock"))[0] is None
    assert redis.store["gamer:k:lock"] == "successor"
    assert await cache.release_lock("k", owner) is False


async def test_skipped_encryption_does_not_hide_redis_ownership_loss():
    redis = FakeRedis()
    cache = make_cache_master(redis, encrypted=False)
    owner = await cache.acquire_lock("k", lock_ttl_seconds=10)
    redis.store["gamer:k:lock"] = "successor"
    assert (
        await cache.set_and_release_lock("k", "secret", 60, owner, encrypt=True)
        is False
    )
    assert (await cache.memory.get("k"))[0] is None
    assert redis.store["gamer:k:lock"] == "successor"


@pytest.mark.parametrize(
    "factory",
    [
        MemoryCache,
        CacheMaster,
        lambda: fake_redis_cache(FakeRedis()),
        lambda: make_cache_master(FakeRedis()),
    ],
)
@pytest.mark.parametrize("lifetime", [None, 60])
@pytest.mark.parametrize("existing_owner", [None, "other", "reader"])
@pytest.mark.parametrize("payload", ["cached", False])
async def test_hit_never_claims_or_releases_lock(
    factory, lifetime, existing_owner, payload
):
    cache = factory()
    await cache.set("k", payload, lifetime)
    if existing_owner is not None:
        assert (
            await cache.acquire_lock("k", lock_ttl_seconds=10, owner=existing_owner)
            == existing_owner
        )

    value, ttl, owner = await cache.get_or_acquire_lock(
        "k", lock_ttl_seconds=10, owner="reader"
    )

    assert value == payload
    assert owner is None
    assert ttl is None if lifetime is None else 0 < ttl <= lifetime
    if existing_owner is None:
        assert (
            await cache.acquire_lock("k", lock_ttl_seconds=10, owner="probe") == "probe"
        )
    else:
        assert await cache.acquire_lock("k", lock_ttl_seconds=10, owner="probe") is None
        assert await cache.release_lock("k", existing_owner) is True


@pytest.mark.parametrize("existing_owner", [None, "other", "reader"])
async def test_master_redis_hit_releases_only_temporary_memory_claim(existing_owner):
    redis = FakeRedis()
    cache = make_cache_master(redis)
    await cache.redis.set("k", "shared", 60)
    if existing_owner is not None:
        assert (
            await cache.redis.acquire_lock(
                "k", lock_ttl_seconds=10, owner=existing_owner
            )
            == existing_owner
        )

    assert await cache.get_or_acquire_lock(
        "k", lock_ttl_seconds=10, owner="reader"
    ) == ("shared", 60, None)
    assert (await cache.memory.get("k"))[0] == "shared"
    assert (await cache.memory.get("k:lock"))[0] is None
    assert redis.store.get("gamer:k:lock") == existing_owner
    assert (
        "gamer:k:lock" not in redis.sets
        if existing_owner is None
        else redis.sets.count("gamer:k:lock") == 1
    )
