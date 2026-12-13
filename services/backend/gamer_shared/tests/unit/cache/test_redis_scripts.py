"""Run the cache's exact Lua against an isolated real Redis process."""

import asyncio
import json
import shutil
import subprocess
import time
from pathlib import Path
from typing import cast

import pytest
from gamer_shared.cache.redis_cache import RedisCache
from upstash_redis.asyncio import Redis


class RedisRestShim:
    """Execute the REST client's command shape using redis-cli JSON output."""

    def __init__(self, socket: Path) -> None:
        self.socket = socket
        self.scripts: list[str] = []
        self.closed = False

    async def command(self, *args):
        process = await asyncio.create_subprocess_exec(
            "redis-cli",
            "-s",
            str(self.socket),
            "--json",
            *(str(arg) for arg in args),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await process.communicate()
        if process.returncode:
            raise RuntimeError(stderr.decode())
        result = stdout.decode().strip()
        if result.startswith("error:"):
            raise RuntimeError(result)
        return json.loads(result)

    async def eval(self, script, *, keys, args):
        self.scripts.append(script)
        return await self.command("EVAL", script, len(keys), *keys, *args)

    async def get(self, key):
        return await self.command("GET", key)

    async def close(self):
        self.closed = True


@pytest.fixture
def redis_rest(tmp_path):
    if not shutil.which("redis-server") or not shutil.which("redis-cli"):
        pytest.skip("Real Lua integration tests require redis-server and redis-cli")
    socket = tmp_path / "redis.sock"
    server = subprocess.Popen(
        [
            "redis-server",
            "--port",
            "0",
            "--unixsocket",
            str(socket),
            "--save",
            "",
            "--appendonly",
            "no",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        deadline = time.monotonic() + 5
        while not socket.exists():
            if server.poll() is not None or time.monotonic() >= deadline:
                pytest.fail("Redis test process did not become ready")
            time.sleep(0.01)
        yield RedisRestShim(socket)
    finally:
        server.terminate()
        server.wait(timeout=5)


@pytest.mark.asyncio
async def test_atomic_claim_contenders_and_owner_fencing(redis_rest):
    cache = RedisCache(cast(Redis, redis_rest))
    bids = await asyncio.gather(
        *(cache.get_or_acquire_lock("k", lock_ttl_seconds=1) for _ in range(12))
    )
    owners = [owner for _, _, owner in bids if owner is not None]
    assert len(owners) == 1
    owner = owners[0]
    assert await cache.renew_lock("k", "wrong", lock_ttl_seconds=20) is False
    assert await cache.renew_lock("k", owner, lock_ttl_seconds=20) is True
    assert 19000 < await redis_rest.command("PTTL", "gamer:k:lock") <= 20000
    assert await cache.release_lock("k", "wrong") is False
    assert await cache.set_and_release_lock("k", "wrong", 60, "wrong") is False
    assert await cache.set_and_release_lock("k", "winner", 60, owner) is True
    assert await cache.set_and_release_lock("k", "stale", 60, owner) is False
    value, ttl, next_owner = await cache.get_or_acquire_lock("k", lock_ttl_seconds=1)
    assert value == "winner"
    assert 0 < ttl <= 60
    assert next_owner is None
    assert await redis_rest.get("gamer:k:lock") is None


@pytest.mark.asyncio
async def test_expired_owner_cannot_change_successor(redis_rest):
    cache = RedisCache(cast(Redis, redis_rest))
    _, _, old = await cache.get_or_acquire_lock("k", lock_ttl_seconds=0.02)
    await asyncio.sleep(0.04)
    _, _, new = await cache.get_or_acquire_lock("k", lock_ttl_seconds=5)
    assert old and new and old != new
    assert await cache.renew_lock("k", old, lock_ttl_seconds=50) is False
    assert await cache.release_lock("k", old) is False
    assert await cache.set_and_release_lock("k", "stale", 60, old) is False
    assert await redis_rest.get("gamer:k:lock") == new
    assert await cache.set_and_release_lock("k", "fresh", None, new) is True
    assert await redis_rest.command("TTL", "gamer:k") == -1
    assert await cache.set_and_release_lock("k", "stale", 60, old) is False
    assert await redis_rest.get("gamer:k") == '"fresh"'


@pytest.mark.asyncio
async def test_atomic_publish_delete_and_ttl(redis_rest):
    cache = RedisCache(cast(Redis, redis_rest))
    for lifetime in (60, None, 0):
        await redis_rest.command("DEL", "gamer:k")
        _, _, owner = await cache.get_or_acquire_lock("k", lock_ttl_seconds=5)
        assert owner
        assert await cache.set_and_release_lock("k", {"ok": True}, lifetime, owner)
        ttl = await redis_rest.command("TTL", "gamer:k")
        assert (
            (0 < ttl <= 60)
            if lifetime == 60
            else ttl == (-1 if lifetime is None else -2)
        )


@pytest.mark.parametrize("lifetime", [None, 60])
@pytest.mark.parametrize("existing_owner", [None, "other", "reader"])
async def test_real_redis_hit_preserves_lock_state(
    redis_rest, lifetime, existing_owner
):
    cache = RedisCache(cast(Redis, redis_rest))
    args = () if lifetime is None else ("EX", lifetime)
    await redis_rest.command("SET", "gamer:k", '"cached"', *args)
    if existing_owner is not None:
        await redis_rest.command("SET", "gamer:k:lock", existing_owner, "PX", 10000)
    before = await redis_rest.command("PTTL", "gamer:k:lock")

    value, ttl, owner = await cache.get_or_acquire_lock(
        "k", lock_ttl_seconds=30, owner="reader"
    )

    assert value == "cached"
    assert ttl is None if lifetime is None else 0 < ttl <= lifetime
    assert owner is None
    assert await redis_rest.get("gamer:k:lock") == existing_owner
    after = await redis_rest.command("PTTL", "gamer:k:lock")
    assert after == -2 if existing_owner is None else 0 < after <= before


@pytest.mark.parametrize("existing_owner", [None, "other"])
async def test_real_redis_zero_ttl_is_a_claimable_miss(redis_rest, existing_owner):
    from gamer_shared.cache.redis_cache import GET_OR_ACQUIRE_LOCK_SCRIPT

    if existing_owner is not None:
        await redis_rest.command("SET", "gamer:k:lock", existing_owner, "PX", 10000)
    # Seed within the same atomic execution to guarantee TTL=0 without sleeps.
    result = await redis_rest.eval(
        'redis.call("set", KEYS[1], "cached", "PX", 100)\n'
        + GET_OR_ACQUIRE_LOCK_SCRIPT,
        keys=["gamer:k", "gamer:k:lock"],
        args=["reader", "10000"],
    )
    assert result == [None, 0, "OK" if existing_owner is None else None]
    assert await redis_rest.get("gamer:k:lock") == (existing_owner or "reader")
