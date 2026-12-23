"""Cache encryption: Fernet key handling and rotation.

The primitive is ``cryptography.fernet.MultiFernet``; what this package owns is
how ``CACHE_ENCRYPTION_KEY`` is parsed into one, what happens when it is absent
or malformed, and that a rotation stays readable through the Redis tier.
"""

from __future__ import annotations

import pytest
from cryptography.fernet import Fernet, InvalidToken, MultiFernet
from gamer_shared.cache.encryption import (
    create_cache_encryptor,
    generate_cache_encryption_key,
)
from gamer_shared.core.errors import ConfigurationError
from gamer_shared.core.settings import SharedSettings

from tests.helpers import (
    CACHE_ENCRYPTION_KEY,
    FakeRedis,
    fake_redis_cache,
    make_encryptor,
)


def test_encryption() -> None:
    new_key = generate_cache_encryption_key()
    encryptor = make_encryptor(f" {new_key} , {CACHE_ENCRYPTION_KEY} ")

    # The *first* key encrypts, so rotation is "prepend the new key, redeploy".
    assert Fernet(new_key).decrypt(encryptor.encrypt(b"secret")) == b"secret"

    # Ciphertext, not an encoding: the plaintext is not recoverable by reading.
    assert b"secret" not in encryptor.encrypt(b"secret")

    with pytest.raises(ConfigurationError, match="CACHE_ENCRYPTION_KEY"):
        create_cache_encryptor(SharedSettings(CACHE_ENCRYPTION_KEY="   ,  "))

    with pytest.raises(ConfigurationError, match="CACHE_ENCRYPTION_KEY"):
        create_cache_encryptor(SharedSettings(CACHE_ENCRYPTION_KEY="not-a-fernet-key"))

    # Unconfigured is not an error -- it degrades to in-process-only credential
    # caching, which the Redis tier enforces by skipping sensitive writes.
    assert create_cache_encryptor(SharedSettings()) is None


def test_decryption() -> None:
    old_key = generate_cache_encryption_key()
    new_key = generate_cache_encryption_key()

    sealed = MultiFernet([Fernet(old_key)]).encrypt(b"secret")

    # Any configured key decrypts, so entries written before a rotation stay
    # readable through it.
    assert make_encryptor(f"{new_key},{old_key}").decrypt(sealed) == b"secret"

    # Rotated past, tampered with, or plaintext planted in an encrypted slot --
    # all fail identically, and callers treat every one as a cache miss.
    encryptor = make_encryptor(new_key)

    for payload in (sealed, b"plaintext"):
        with pytest.raises(InvalidToken):
            encryptor.decrypt(payload)


async def test_roundtrip() -> None:
    settings = SharedSettings(CACHE_ENCRYPTION_KEY=CACHE_ENCRYPTION_KEY)
    redis = FakeRedis()
    cache = fake_redis_cache(redis, encryptor=create_cache_encryptor(settings))

    await cache.set("token", {"access_token": "secret"}, 60, encrypt=True)

    # What lands in Upstash is ciphertext; what comes back out is the value.
    assert "secret" not in redis.store["gamer:token"]
    assert await cache.get("token", encrypted=True) == ({"access_token": "secret"}, 60)

    # A peer service configured from the same secret reads that write -- the
    # whole reason the key is shared rather than per-service.
    peer = fake_redis_cache(redis, encryptor=create_cache_encryptor(settings))

    assert await peer.get("token", encrypted=True) == ({"access_token": "secret"}, 60)

    # It survives a rotation, because the old key is still in the list.
    rotated = fake_redis_cache(
        redis,
        encryptor=make_encryptor(
            f"{generate_cache_encryption_key()},{CACHE_ENCRYPTION_KEY}"
        ),
    )

    assert await rotated.get("token", encrypted=True) == (
        {"access_token": "secret"},
        60,
    )

    # Once the old key is dropped the entry is unreadable, which is a miss and
    # therefore a refetch -- retiring a key costs one origin call, not an outage.
    dropped = fake_redis_cache(
        redis, encryptor=make_encryptor(generate_cache_encryption_key())
    )

    assert await dropped.get("token", encrypted=True) == (None, None)
