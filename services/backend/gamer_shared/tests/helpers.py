"""Shared test doubles and constants.

Separate from ``conftest.py`` on purpose: conftest is loaded by pytest to
provide fixtures and is not meant to be imported by test modules. Anything a
test needs to reference by name — a fake, a constant, a builder — lives here
and is imported normally.
"""

from __future__ import annotations

import base64
import json
from typing import Any, cast

from cryptography.fernet import MultiFernet
from cryptography.hazmat.primitives.asymmetric import rsa
from gamer_shared.cache.cache_master import CacheMaster
from gamer_shared.cache.encryption import create_cache_encryptor
from gamer_shared.cache.memory_cache import MemoryCache
from gamer_shared.cache.redis_cache import (
    GET_OR_ACQUIRE_LOCK_SCRIPT,
    PUBLISH_LOCK_SCRIPT,
    RELEASE_LOCK_SCRIPT,
    RENEW_LOCK_SCRIPT,
    RedisCache,
)
from gamer_shared.core.settings import SharedSettings
from upstash_redis.asyncio import Redis

ISSUER = "https://gamer-test.zitadel.cloud"
PROJECT_ID = "123456789"
CLIENT_ID = "storage-api-client-id"
KEY_ID = "test-key-1"
NAMESPACE = "gamer"

# Deterministic so the value survives this module being imported under more
# than one name. A Fernet key is 32 url-safe base64 encoded bytes.
CACHE_ENCRYPTION_KEY = base64.urlsafe_b64encode(bytes(range(32))).decode("ascii")


class FakeJWKSCache:
    """Serves a single in-memory signing key, no network."""

    def __init__(self, private_key: rsa.RSAPrivateKey) -> None:
        self._public_key = private_key.public_key()
        self.calls = 0

    async def get_signing_key(self, kid: str | None) -> Any:
        self.calls += 1

        if kid not in (KEY_ID, None):
            raise AssertionError(f"unexpected kid {kid!r}")

        return self._public_key

    async def refresh(self) -> None:
        self.calls += 1


class FakeRedis:
    """Minimal in-memory stand-in for the Upstash async client."""

    def __init__(self, *, fail: bool = False) -> None:
        self.store: dict[str, str] = {}
        self.ttls: dict[str, int] = {}
        self.gets: list[str] = []
        self.sets: list[str] = []
        self.pipelines = 0
        self.fail = fail

    def pipeline(self) -> FakePipeline:
        return FakePipeline(self)

    async def close(self) -> None:
        return None

    async def get(self, key: str) -> str | None:
        if self.fail:
            raise RuntimeError("redis unavailable")

        self.gets.append(key)

        return self.store.get(key)

    async def ttl(self, key: str) -> int:
        if self.fail:
            raise RuntimeError("redis unavailable")

        if key not in self.store:
            return -2

        return self.ttls.get(key, -1)

    async def set(self, key: str, value: str, **kwargs: Any) -> str | None:
        if self.fail:
            raise RuntimeError("redis unavailable")

        if kwargs.get("nx") and key in self.store:
            return None

        self.sets.append(key)
        self.store[key] = value

        if "ex" in kwargs:
            self.ttls[key] = int(kwargs["ex"])

        return "OK"

    async def delete(self, *keys: str) -> int:
        if self.fail:
            raise RuntimeError("redis unavailable")

        for key in keys:
            self.store.pop(key, None)
            self.ttls.pop(key, None)

        return len(keys)

    async def eval(
        self, script: str, keys: list[str] | None = None, args: list[str] | None = None
    ) -> Any:
        if self.fail:
            raise RuntimeError("redis unavailable")

        if script == GET_OR_ACQUIRE_LOCK_SCRIPT:
            assert keys is not None and args is not None
            key, lock = keys
            owner, lifetime = args
            self.gets.append(key)
            value = self.store.get(key)
            ttl = self.ttls.get(key, -1) if key in self.store else -2
            if value is not None and (ttl > 0 or ttl == -1):
                return [value, ttl, None]

            acquired = None

            if lock not in self.store:
                self.store[lock] = owner
                self.ttls[lock] = int(lifetime) // 1000
                self.sets.append(lock)
                acquired = "OK"

            return [None, ttl, acquired]

        if script == RENEW_LOCK_SCRIPT:
            assert keys is not None and args is not None
            key = keys[0]
            owner, lifetime = args

            if self.store.get(key) != owner:
                return 0

            self.ttls[key] = int(lifetime) // 1000

            return 1

        if script == PUBLISH_LOCK_SCRIPT:
            assert keys is not None and args is not None
            lock, key = keys
            owner, payload, lifetime = args

            if self.store.get(lock) != owner:
                return 0

            # Mirror the atomic Lua with no suspension between owner check,
            # publication and unlock. SET without EX clears an existing TTL.
            self.ttls.pop(key, None)

            if lifetime == "delete":
                self.store.pop(key, None)

            else:
                self.sets.append(key)
                self.store[key] = payload

                if lifetime != "persist":
                    self.ttls[key] = int(lifetime)

            self.store.pop(lock, None)
            self.ttls.pop(lock, None)

            return 1

        if script != RELEASE_LOCK_SCRIPT:
            raise AssertionError(f"unexpected script {script!r}")

        # Mirrors the Lua: delete only when the caller still owns the lock.
        key = (keys or [""])[0]
        owner = (args or [""])[0]

        if self.store.get(key) == owner:
            self.store.pop(key, None)
            self.ttls.pop(key, None)

            return 1

        return 0


class FakePipeline:
    """Queues commands and replays them against the fake on ``exec``."""

    def __init__(self, redis: FakeRedis) -> None:
        self._redis = redis
        self._commands: list[tuple[str, tuple[Any, ...], dict[str, Any]]] = []

    def get(self, key: str) -> FakePipeline:
        self._commands.append(("get", (key,), {}))

        return self

    def ttl(self, key: str) -> FakePipeline:
        self._commands.append(("ttl", (key,), {}))

        return self

    def set(self, key: str, value: str, **kwargs: Any) -> FakePipeline:
        self._commands.append(("set", (key, value), kwargs))

        return self

    def eval(
        self, script: str, keys: list[str] | None = None, args: list[str] | None = None
    ) -> FakePipeline:
        self._commands.append(("eval", (script,), {"keys": keys, "args": args}))

        return self

    async def exec(self) -> list[Any]:
        self._redis.pipelines += 1

        results = [
            await getattr(self._redis, name)(*args, **kwargs)
            for name, args, kwargs in self._commands
        ]
        self._commands = []

        return results


def make_encryptor(keys: str = CACHE_ENCRYPTION_KEY) -> MultiFernet:
    """Build an encryptor from a key list the way a real service does."""

    encryptor = create_cache_encryptor(SharedSettings(CACHE_ENCRYPTION_KEY=keys))

    assert encryptor is not None

    return encryptor


def fake_redis_cache(
    redis: FakeRedis,
    *,
    namespace: str = NAMESPACE,
    encryptor: MultiFernet | None = None,
) -> RedisCache:
    """Wire a ``RedisCache`` onto the fake.

    ``RedisCache`` is typed against the concrete Upstash client rather than a
    hand-written protocol of its own, so this cast is the single place where a
    test double is reconciled with the client it stands in for.
    """

    return RedisCache(cast(Redis, redis), namespace=namespace, encryptor=encryptor)


def make_cache_master(redis: FakeRedis, *, encrypted: bool = True) -> CacheMaster:
    """A cache wired the way ``CacheMaster(settings)`` wires a real service."""

    return CacheMaster(
        memory=MemoryCache(),
        redis=fake_redis_cache(
            redis, encryptor=make_encryptor() if encrypted else None
        ),
    )


def namespaced(key: str) -> str:
    return f"{NAMESPACE}:{key}"


def seal(value: Any) -> str:
    """Encrypt exactly as ``RedisCache.set(..., encrypt=True)`` would."""

    return (
        make_encryptor()
        .encrypt(json.dumps(value, separators=(",", ":"), default=str).encode("utf-8"))
        .decode("ascii")
    )


def unseal(payload: str) -> Any:
    return json.loads(make_encryptor().decrypt(payload.encode("utf-8")))
