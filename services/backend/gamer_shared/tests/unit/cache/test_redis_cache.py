"""Upstash Redis tier, against the in-memory fake from ``tests/helpers.py``.

Unit scope: the fake stands in for the Upstash REST client, so what is under
test is this package's encoding, namespacing, encryption and lock protocol —
not Upstash itself. The real client is exercised in the integration suite.
"""

from __future__ import annotations

import json
from typing import Any

import pytest
from gamer_shared.cache.redis_cache import RedisCache, create_redis_cache
from gamer_shared.core.settings import SharedSettings

from tests.helpers import FakeRedis, fake_redis_cache, make_encryptor, unseal


async def test_set() -> None:
    redis = FakeRedis()
    cache = fake_redis_cache(redis, namespace="gamer", encryptor=make_encryptor())

    await cache.set("dev:jwks:abc", {"keys": []}, 60)

    # Namespaced and JSON encoded, so every service reads the same bytes.
    assert json.loads(redis.store["gamer:dev:jwks:abc"]) == {"keys": []}
    assert redis.ttls["gamer:dev:jwks:abc"] == 60

    # Sensitive values never reach Upstash in the clear.
    await cache.set("token", {"access_token": "secret"}, 60, encrypt=True)

    assert "secret" not in redis.store["gamer:token"]

    # An already-expired TTL is not written at all.
    await cache.set("stale", "v", 0)

    assert "gamer:stale" not in redis.store

    # With no key configured the sensitive write is dropped, not downgraded:
    # losing the shared-cache benefit beats publishing a live bearer token to a
    # store the whole platform can read.
    unencrypted = FakeRedis()

    await fake_redis_cache(unencrypted, encryptor=None).set(
        "token", {"access_token": "secret"}, 60, encrypt=True
    )

    assert unencrypted.store == {}


async def test_get() -> None:
    redis = FakeRedis()
    cache = fake_redis_cache(redis, namespace="gamer", encryptor=make_encryptor())

    assert await cache.get("missing") == (None, None)

    await cache.set("token", {"access_token": "secret"}, 60, encrypt=True)
    redis.pipelines = 0

    # The value and its remaining lifetime come back in one pipelined request,
    # so the tier above can age its own copy without being told a TTL.
    assert await cache.get("token", encrypted=True) == ({"access_token": "secret"}, 60)
    assert redis.pipelines == 1

    # A key with no expiry has no lifetime to report, and neither does a key
    # that is not there -- Redis answers -1 and -2, and neither is a duration.
    await cache.set("forever", "v")

    assert await cache.get("forever") == ("v", None)

    # Rotated past every configured key, tampered with, or plaintext planted in
    # an encrypted slot: all are a miss, which makes rotation a self-healing
    # refetch rather than an outage.
    redis.store["gamer:token"] = "not-a-fernet-token"

    assert await cache.get("token", encrypted=True) == (None, None)

    # A Redis outage degrades to a miss instead of failing the request.
    assert await fake_redis_cache(FakeRedis(fail=True)).get("k") == (None, None)
    assert await RedisCache(None).get("k") == (None, None)


async def test_delete() -> None:
    redis = FakeRedis()
    cache = fake_redis_cache(redis, namespace="gamer")

    await cache.set("k", "v", 60)
    await cache.delete("k")

    assert "gamer:k" not in redis.store


async def test_expiry() -> None:
    # Expiry is Redis', not ours: what this tier owes is passing the TTL
    # through as an EX on every write so nothing is ever stored unbounded.
    redis = FakeRedis()
    cache = fake_redis_cache(redis, namespace="gamer")

    await cache.set("k", "v", 60)
    await cache.acquire_lock("locked", lock_ttl_seconds=10)

    assert redis.ttls["gamer:k"] == 60
    assert redis.ttls["gamer:locked:lock"] == 10


async def test_acquire_lock() -> None:
    redis = FakeRedis()
    cache = fake_redis_cache(redis, namespace="gamer")

    owner = await cache.acquire_lock("k", lock_ttl_seconds=10)

    assert owner is not None
    assert redis.store["gamer:k:lock"] == owner
    assert await cache.acquire_lock("k", lock_ttl_seconds=10) is None

    # The poll loop batches the read, the TTL and the lock bid, so waiting out
    # a stampede costs one HTTP request per tick rather than three.
    value, ttl, contender = await cache.get_or_acquire_lock("k", lock_ttl_seconds=10)

    assert (value, ttl, contender) == (None, None, None)
    assert redis.pipelines == 0

    # Nothing to coordinate through, so the caller is told to go to the origin
    # rather than being blocked by a cache it cannot reach.
    assert await RedisCache(None).acquire_lock("k", lock_ttl_seconds=10) is not None
    assert (
        await fake_redis_cache(FakeRedis(fail=True)).acquire_lock(
            "k", lock_ttl_seconds=10
        )
        is not None
    )


async def test_release_lock() -> None:
    redis = FakeRedis()
    cache = fake_redis_cache(redis, namespace="gamer")

    owner = await cache.acquire_lock("k", lock_ttl_seconds=10)
    assert owner is not None

    await cache.release_lock("k", owner)

    assert "gamer:k:lock" not in redis.store

    # A lock whose TTL lapsed may already belong to someone else; releasing it
    # then would let a third instance in while the second is still minting.
    redis.store["gamer:k:lock"] = "a-newer-owner"

    await cache.release_lock("k", owner)

    assert redis.store["gamer:k:lock"] == "a-newer-owner"


async def test_set_and_release_lock() -> None:
    redis = FakeRedis()
    cache = fake_redis_cache(redis, namespace="gamer", encryptor=make_encryptor())

    owner = await cache.acquire_lock("token", lock_ttl_seconds=10)
    assert owner is not None

    redis.pipelines = 0
    await cache.set_and_release_lock(
        "token", {"access_token": "secret"}, 60, owner, encrypt=True
    )

    # Publish and unlock are the same request, so there is no window in which
    # the lock is free but the value the waiters want is not yet there.
    assert redis.pipelines == 0  # one atomic EVAL, not a non-atomic pipeline
    assert "secret" not in redis.store["gamer:token"]
    assert unseal(redis.store["gamer:token"]) == {"access_token": "secret"}
    assert redis.ttls["gamer:token"] == 60
    assert "gamer:token:lock" not in redis.store

    # Nothing worth publishing still hands the lock back -- otherwise a failed
    # mint would wedge every waiter until the lock TTL lapsed.
    stale = await cache.acquire_lock("token", lock_ttl_seconds=10)
    assert stale is not None

    await cache.set_and_release_lock("token", {"access_token": "expired"}, 0, stale)

    assert "gamer:token:lock" not in redis.store


def test_create_redis_cache(settings: SharedSettings) -> None:
    # Upstash unconfigured is a supported deployment: the tier is built, wired
    # and simply disabled, so callers need no branch of their own.
    cache = create_redis_cache(settings)

    assert cache.enabled is False
    assert cache.namespace == settings.cache_namespace
    # The encryptor is independent of Upstash -- it comes from a secret every
    # service shares, and a missing one must not look like a missing cache.
    assert cache.encryption_enabled is True
    assert create_redis_cache(SharedSettings()).encryption_enabled is False


@pytest.mark.parametrize("ttl", [0, -2, -3, None, "invalid"])
@pytest.mark.parametrize("claim", [False, True])
async def test_unsafe_ttl_is_a_miss(ttl: Any, claim: bool) -> None:
    redis = FakeRedis()
    cache = fake_redis_cache(redis)
    redis.store["gamer:k"] = '"expired"'
    redis.ttls["gamer:k"] = ttl

    result = (
        await cache.get_or_acquire_lock("k", lock_ttl_seconds=10)
        if claim
        else await cache.get("k")
    )

    assert result[:2] == (None, None)


@pytest.mark.parametrize(
    "value",
    [
        "123",
        "true",
        "false",
        "null",
        "[]",
        "{}",
        '"quoted"',
        "",
        "plain",
        123,
        True,
        False,
        [],
        {},
    ],
)
@pytest.mark.parametrize("encrypted", [False, True])
async def test_json_types_roundtrip(value: Any, encrypted: bool) -> None:
    redis = FakeRedis()
    cache = fake_redis_cache(redis, encryptor=make_encryptor())

    await cache.set("k", value, 60, encrypt=encrypted)
    actual, ttl = await cache.get("k", encrypted=encrypted)

    assert actual == value
    assert type(actual) is type(value)
    assert ttl == 60


@pytest.mark.parametrize("ttl", [None, 60, 0, -2])
@pytest.mark.parametrize("successor_holds_lock", [False, True])
async def test_stale_owner_cannot_publish_or_delete(
    ttl: int | None, successor_holds_lock: bool
) -> None:
    redis = FakeRedis()
    cache = fake_redis_cache(redis)
    await cache.set("k", "new", 60)

    if successor_holds_lock:
        await cache.acquire_lock("k", owner="successor", lock_ttl_seconds=60)

    assert await cache.set_and_release_lock("k", "old", ttl, "stale") is False
    assert await cache.get("k") == ("new", 60)
    assert redis.store.get("gamer:k:lock") == (
        "successor" if successor_holds_lock else None
    )


@pytest.mark.parametrize("ttl", [0, -2])
async def test_nonpositive_set_deletes_existing_value(ttl: int) -> None:
    cache = fake_redis_cache(FakeRedis())
    await cache.set("k", "previous", 60)
    await cache.set("k", "expired", ttl)

    assert await cache.get("k") == (None, None)


@pytest.mark.parametrize("ttl", [None, 60, 0, -2])
async def test_current_owner_publication_lifetime(ttl: int | None) -> None:
    cache = fake_redis_cache(FakeRedis())
    await cache.set("k", "previous", 60)
    await cache.acquire_lock("k", owner="current", lock_ttl_seconds=60)

    assert await cache.set_and_release_lock("k", "123", ttl, "current") is True
    assert await cache.get("k") == (
        (None, None) if ttl is not None and ttl <= 0 else ("123", ttl)
    )
    assert await cache.acquire_lock("k", owner="next", lock_ttl_seconds=60) == "next"
