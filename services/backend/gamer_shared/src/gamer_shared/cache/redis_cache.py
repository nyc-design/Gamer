# gamer_shared/cache/redis_cache.py

"""Upstash Redis tier.

Shared across every Cloud Run instance of every service, so a token or JWKS
fetched by one instance is reused by the next cold start instead of hitting
ZITADEL again.

Two properties matter here beyond plain get/set:

* **Encryption.** Values written with ``encrypt=True`` go through
  :class:`cryptography.fernet.MultiFernet` first, so Upstash never holds a
  usable bearer token. With no key configured the write is skipped entirely
  rather than falling back to plaintext.
* **Single flight.** ``acquire_lock`` / ``release_lock`` let one instance mint
  an artifact while the rest wait for it, so a scale-out burst that all misses
  the same cold key produces one origin call instead of fifty.

The method surface deliberately mirrors
:class:`~gamer_shared.cache.memory_cache.MemoryCache` and
:class:`~gamer_shared.cache.cache_master.CacheMaster`, so ``cache.get(...)``,
``cache.memory.get(...)`` and ``cache.redis.get(...)`` all mean the same thing
at their own tier.

The cache is best-effort: any Redis failure is logged and treated as a miss, so
a Redis outage degrades to direct ZITADEL calls rather than failing requests.

Owner-checked publication, release, and renewal share these result meanings:
``True`` means applied, ``False`` means ownership lost, and ``None`` means
skipped or unavailable. MemoryCache returns only bool. CacheMaster also returns
bool, using the memory result when Redis returns None; that fallback provides
only process-local coordination, not distributed exclusion.
"""

from __future__ import annotations

import json
import uuid
from typing import Any

from cryptography.fernet import InvalidToken, MultiFernet
from upstash_redis.asyncio import Redis

from gamer_shared.cache.encryption import create_cache_encryptor
from gamer_shared.core.logging import get_logger
from gamer_shared.core.settings import SharedSettings

logger = get_logger(__name__)

# Canonical compare-and-delete unlock: only the owner may release, so a lock
# whose TTL already lapsed and was re-taken by someone else is left alone.
RELEASE_LOCK_SCRIPT = """
if redis.call("get", KEYS[1]) == ARGV[1] then
    return redis.call("del", KEYS[1])
else
    return 0
end
"""


# Compare, publish and unlock atomically. A lapsed owner must not overwrite a
# successor's result, even if the successor has already released its lock.
PUBLISH_LOCK_SCRIPT = """
if redis.call("get", KEYS[1]) ~= ARGV[1] then
    return 0
end
if ARGV[3] == "delete" then
    redis.call("del", KEYS[2])
elseif ARGV[3] == "persist" then
    redis.call("set", KEYS[2], ARGV[2])
else
    redis.call("set", KEYS[2], ARGV[2], "EX", ARGV[3])
end
redis.call("del", KEYS[1])
return 1
"""


# Read, lifetime and lock claim share a single Redis execution boundary.
GET_OR_ACQUIRE_LOCK_SCRIPT = """
local value = redis.call("get", KEYS[1])
local ttl = redis.call("ttl", KEYS[1])
if value and (ttl > 0 or ttl == -1) then
    return {value, ttl, false}
end
local acquired = redis.call("set", KEYS[2], ARGV[1], "PX", ARGV[2], "NX")
return {false, ttl, acquired or false}
"""

RENEW_LOCK_SCRIPT = """
if redis.call("get", KEYS[1]) == ARGV[1] then
    return redis.call("pexpire", KEYS[1], ARGV[2])
end
return 0
"""


def _lock_key(key: str) -> str:
    """Where the single-flight lock for ``key`` lives.

    Matched byte for byte by the memory tier, so both tiers lock the same name
    for the same artifact.
    """

    return f"{key}:lock"


def _entry(value: Any, raw_ttl: Any) -> tuple[Any | None, float | None]:
    """Pair a decoded value with its remaining lifetime.

    Only Redis TTL ``-1`` denotes permanence. A zero TTL is too close to
    expiry to backfill safely; missing or invalid TTLs are cache misses.
    """

    if value is None:
        return None, None

    try:
        ttl = int(raw_ttl)

    except (TypeError, ValueError):
        return None, None

    if ttl == -1:
        return value, None

    return (value, float(ttl)) if ttl > 0 else (None, None)


class RedisCache:
    """Thin JSON cache over Upstash Redis."""

    def __init__(
        self,
        client: Redis | None,
        *,
        namespace: str = "gamer",
        encryptor: MultiFernet | None = None,
    ) -> None:
        self._client = client
        self._namespace = namespace
        self._encryptor = encryptor
        self._warned_unencrypted = False

    @property
    def enabled(self) -> bool:
        return self._client is not None

    @property
    def namespace(self) -> str:
        return self._namespace

    @property
    def encryption_enabled(self) -> bool:
        return self._encryptor is not None

    def _namespaced(self, key: str) -> str:
        return (
            key if key.startswith(f"{self._namespace}:") else f"{self._namespace}:{key}"
        )

    async def get(
        self, key: str, *, encrypted: bool = False
    ) -> tuple[Any | None, float | None]:
        """The value and its remaining lifetime, or ``(None, None)`` on a miss.

        Read and TTL go out as one pipelined request, so reporting the lifetime
        costs nothing over a bare ``GET`` — and it is what lets the tier above
        backfill its own copy without being told how long to keep it.
        """

        if self._client is None:
            return None, None

        pipeline = self._client.pipeline()
        pipeline.get(self._namespaced(key))
        pipeline.ttl(self._namespaced(key))

        try:
            raw, ttl = await pipeline.exec()

        except Exception as exc:  # noqa: BLE001 — cache failures must never fail a request
            logger.warning("Redis get failed", key=key, error=str(exc))

            return None, None

        return _entry(self._decode(raw, key, encrypted=encrypted), ttl)

    def _decode(self, raw: Any, key: str, *, encrypted: bool) -> Any | None:
        if raw is None:
            return None

        if encrypted:
            if self._encryptor is None:
                return None

            try:
                raw = self._encryptor.decrypt(str(raw).encode("utf-8")).decode("utf-8")

            except InvalidToken:
                # Rotated past every configured key, tampered with, or a
                # plaintext value planted in an encrypted slot. All of them are
                # a miss, which makes key rotation a self-healing refetch.
                logger.warning(
                    "Discarding an unreadable encrypted cache value", key=key
                )

                return None

        try:
            return json.loads(raw)

        except (TypeError, ValueError):
            return raw

    async def set(
        self,
        key: str,
        value: Any,
        ttl_seconds: int | None = None,
        *,
        encrypt: bool = False,
    ) -> None:
        if self._client is None:
            return

        if ttl_seconds is not None and ttl_seconds <= 0:
            await self.delete(key)

            return

        payload = self._encode(value, encrypt=encrypt)

        if payload is None:
            return

        try:
            if ttl_seconds is None:
                await self._client.set(self._namespaced(key), payload)

            else:
                await self._client.set(
                    self._namespaced(key), payload, ex=int(ttl_seconds)
                )

        except Exception as exc:  # noqa: BLE001
            logger.warning("Redis set failed", key=key, error=str(exc))

    def _encode(self, value: Any, *, encrypt: bool) -> str | None:
        """The wire payload, or ``None`` when it must not be written at all."""

        payload = json.dumps(value, separators=(",", ":"), default=str)

        if not encrypt:
            return payload

        if self._encryptor is None:
            # Better to lose the shared-cache benefit than to publish a live
            # credential to a store the whole platform can read.
            if not self._warned_unencrypted:
                logger.warning(
                    "Skipping Redis write for a sensitive value: CACHE_ENCRYPTION_KEY is not configured"
                )
                self._warned_unencrypted = True

            return None

        return self._encryptor.encrypt(payload.encode("utf-8")).decode("ascii")

    async def delete(self, key: str) -> None:
        if self._client is None:
            return

        try:
            await self._client.delete(self._namespaced(key))

        except Exception as exc:  # noqa: BLE001
            logger.warning("Redis delete failed", key=key, error=str(exc))

    # ---------------------------------------------------------- single flight

    async def acquire_lock(
        self, key: str, *, lock_ttl_seconds: float, owner: str | None = None
    ) -> str | None:
        """Try to become the one instance that refreshes ``key``.

        Returns an owner token on success and ``None`` when another instance
        holds the lock. The lock lives at ``<key>:lock`` so that callers pass
        the artifact's key here exactly as they do to ``get``/``set``.

        When Redis is unavailable or unconfigured there is nothing to
        coordinate through, so the caller is told it owns the lock and
        proceeds to the origin — availability over de-duplication.
        """

        owner = owner or uuid.uuid4().hex

        if self._client is None:
            return owner

        try:
            acquired = await self._client.set(
                self._namespaced(_lock_key(key)),
                owner,
                ex=int(lock_ttl_seconds),
                nx=True,
            )

        except Exception as exc:  # noqa: BLE001
            logger.warning("Redis lock acquire failed", key=key, error=str(exc))

            return owner

        return owner if acquired else None

    async def release_lock(self, key: str, owner: str) -> bool | None:
        """Release only our lock: True applied, False lost, None unavailable.

        A lock whose TTL already expired may have been taken by someone else;
        deleting it then would let a third instance in while the second is
        still minting. The check and the delete have to be atomic, so this is
        the canonical Redlock release script rather than a read-then-delete.
        """

        if self._client is None:
            return

        try:
            return bool(
                await self._client.eval(
                    RELEASE_LOCK_SCRIPT,
                    keys=[self._namespaced(_lock_key(key))],
                    args=[owner],
                )
            )

        except Exception as exc:  # noqa: BLE001
            logger.warning("Redis lock release failed", key=key, error=str(exc))

    async def renew_lock(
        self, key: str, owner: str, *, lock_ttl_seconds: float
    ) -> bool | None:
        """Renew only our lock: True applied, False lost, None unavailable."""

        if self._client is None:
            return None

        try:
            return bool(
                await self._client.eval(
                    RENEW_LOCK_SCRIPT,
                    keys=[self._namespaced(_lock_key(key))],
                    args=[owner, str(max(1, int(lock_ttl_seconds * 1000)))],
                )
            )

        except Exception as exc:  # noqa: BLE001
            logger.warning("Redis lock renewal failed", key=key, error=str(exc))

            return None

    async def get_or_acquire_lock(
        self,
        key: str,
        *,
        lock_ttl_seconds: float,
        encrypted: bool = False,
        owner: str | None = None,
    ) -> tuple[Any | None, float | None, str | None]:
        """Atomically read value/TTL and bid for its lock in one request.

        A usable hit returns no owner and leaves existing locks untouched.
        Zero-TTL entries are misses, matching the lifetime decoder. On an
        outage the owner token permits best-effort origin work, not a promise
        of distributed exclusion.
        """

        owner = owner or uuid.uuid4().hex

        if self._client is None:
            return None, None, owner

        try:
            raw, ttl, acquired = await self._client.eval(
                GET_OR_ACQUIRE_LOCK_SCRIPT,
                keys=[self._namespaced(key), self._namespaced(_lock_key(key))],
                args=[owner, str(max(1, int(lock_ttl_seconds * 1000)))],
            )

        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "Redis atomic read and claim failed", key=key, error=str(exc)
            )

            return None, None, owner

        value, remaining = _entry(self._decode(raw, key, encrypted=encrypted), ttl)

        return value, remaining, (owner if acquired else None)

    async def set_and_release_lock(
        self,
        key: str,
        value: Any,
        ttl_seconds: int | None,
        owner: str,
        *,
        encrypt: bool = False,
    ) -> bool | None:
        """Atomically publish and unlock only while still owning the lease.

        False means ownership was lost; None means Redis is unavailable or
        publication was skipped. Callers may retain a local result in the
        latter case, but must never backfill one rejected by Redis.
        """

        if self._client is None:
            return None

        expired = ttl_seconds is not None and ttl_seconds <= 0
        payload = "" if expired else self._encode(value, encrypt=encrypt)

        if payload is None:
            released = await self.release_lock(key, owner)

            return False if released is False else None

        lifetime = (
            "delete"
            if expired
            else "persist"
            if ttl_seconds is None
            else str(int(ttl_seconds))
        )

        try:
            return bool(
                await self._client.eval(
                    PUBLISH_LOCK_SCRIPT,
                    keys=[self._namespaced(_lock_key(key)), self._namespaced(key)],
                    args=[owner, payload, lifetime],
                )
            )

        except Exception as exc:  # noqa: BLE001
            logger.warning("Redis publish and unlock failed", key=key, error=str(exc))

            return None

    async def aclose(self) -> None:
        if self._client is None:
            return

        try:
            await self._client.close()

        except Exception as exc:  # noqa: BLE001
            logger.warning("Redis close failed", error=str(exc))


def create_redis_client(settings: SharedSettings) -> Redis | None:
    """Build the Upstash client, or ``None`` when Upstash is not configured.

    ``read_your_writes`` stays on (the client's default): it sends a sync token
    so an instance that has just written a token is guaranteed to read it back.
    """

    if not settings.upstash_configured:
        logger.info(
            "Upstash is not configured; falling back to in-process caching only"
        )

        return None

    return Redis(
        url=str(settings.upstash_redis_rest_url),
        token=str(settings.upstash_redis_rest_token),
        rest_retries=settings.upstash_rest_retries,
        rest_retry_interval=settings.upstash_rest_retry_interval_seconds,
    )


def create_redis_cache(settings: SharedSettings) -> RedisCache:
    """Build the Redis cache tier from settings alone (disabled when unconfigured)."""

    return RedisCache(
        create_redis_client(settings),
        namespace=settings.cache_namespace,
        encryptor=create_cache_encryptor(settings),
    )
