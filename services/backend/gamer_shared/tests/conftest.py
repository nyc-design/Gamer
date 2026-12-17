"""Pytest fixtures.

Only fixtures live here. Anything a test needs to reference by name -- a fake,
a constant, a builder -- lives in ``tests.helpers`` and is imported normally.
"""

from __future__ import annotations

import time
from typing import Any

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from gamer_shared.cache.cache_master import CacheMaster
from gamer_shared.core.settings import SharedSettings

from tests.helpers import (
    CACHE_ENCRYPTION_KEY,
    CLIENT_ID,
    ISSUER,
    KEY_ID,
    PROJECT_ID,
    FakeJWKSCache,
    FakeRedis,
    make_cache_master,
)

# The ``mongodb`` fixture: a real, empty database per test.
pytest_plugins = ["gamer_shared.database.testing"]


@pytest.fixture
def settings() -> SharedSettings:
    return SharedSettings(
        SERVICE_NAME="storage-api",
        ZITADEL_ISSUER=f"{ISSUER}/",
        ZITADEL_CLIENT_ID=CLIENT_ID,
        ZITADEL_CLIENT_SECRET="storage-api-client-secret",
        ZITADEL_PROJECT_ID=PROJECT_ID,
        CACHE_ENCRYPTION_KEY=CACHE_ENCRYPTION_KEY,
    )


@pytest.fixture(scope="session")
def rsa_private_key() -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.fixture
def make_token(rsa_private_key: rsa.RSAPrivateKey):
    def _make_token(**overrides: Any) -> str:
        now = int(time.time())

        claims: dict[str, Any] = {
            "iss": ISSUER,
            "sub": "user-1",
            "aud": [PROJECT_ID, CLIENT_ID],
            "iat": now,
            "exp": now + 900,
            "scope": "library:read",
        }
        claims.update(overrides)

        return jwt.encode(
            claims, rsa_private_key, algorithm="RS256", headers={"kid": KEY_ID}
        )

    return _make_token


@pytest.fixture
def jwks_cache(rsa_private_key: rsa.RSAPrivateKey) -> FakeJWKSCache:
    return FakeJWKSCache(rsa_private_key)


@pytest.fixture
def fake_redis() -> FakeRedis:
    return FakeRedis()


@pytest.fixture
def cache_master(fake_redis: FakeRedis) -> CacheMaster:
    return make_cache_master(fake_redis)
