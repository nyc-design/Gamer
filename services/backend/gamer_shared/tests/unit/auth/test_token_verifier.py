from __future__ import annotations

import asyncio
import hashlib
import time
from typing import Any

import httpx
import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from gamer_shared.cache.cache_master import CacheMaster
from gamer_shared.cache.memory_cache import MemoryCache
from gamer_shared.core.errors import AuthenticationError, ConfigurationError
from gamer_shared.core.settings import SharedSettings
from gamer_shared.dependencies.auth.token_verifier import JWKSCache, TokenVerifier
from jwt.algorithms import RSAAlgorithm

from tests.helpers import (
    CLIENT_ID,
    ISSUER,
    KEY_ID,
    PROJECT_ID,
    FakeJWKSCache,
    FakeRedis,
    fake_redis_cache,
)


def _verifier(settings: SharedSettings, jwks_cache: FakeJWKSCache) -> TokenVerifier:
    return TokenVerifier(settings, jwks_cache=jwks_cache)  # type: ignore[arg-type]


async def test_valid_token_is_verified_locally(
    settings: SharedSettings, jwks_cache: FakeJWKSCache, make_token: Any
) -> None:
    claims = await _verifier(settings, jwks_cache).verify(make_token())

    assert claims["sub"] == "user-1"
    assert claims["scope"] == "library:read"
    assert jwks_cache.calls == 1


async def test_expired_token_is_rejected(
    settings: SharedSettings, jwks_cache: FakeJWKSCache, make_token: Any
) -> None:
    now = int(time.time())
    token = make_token(iat=now - 7200, exp=now - 3600)

    with pytest.raises(AuthenticationError):
        await _verifier(settings, jwks_cache).verify(token)


async def test_token_from_another_issuer_is_rejected(
    settings: SharedSettings, jwks_cache: FakeJWKSCache, make_token: Any
) -> None:
    with pytest.raises(AuthenticationError):
        await _verifier(settings, jwks_cache).verify(
            make_token(iss="https://evil.example")
        )


async def test_token_for_another_audience_is_rejected(
    settings: SharedSettings, jwks_cache: FakeJWKSCache, make_token: Any
) -> None:
    with pytest.raises(AuthenticationError):
        await _verifier(settings, jwks_cache).verify(
            make_token(aud=["some-other-project"])
        )


async def test_a_named_audience_replaces_the_configured_ones(
    settings: SharedSettings, jwks_cache: FakeJWKSCache, make_token: Any
) -> None:
    verifier = _verifier(settings, jwks_cache)

    # An ID token is made out to the login application, which is not one of the audiences access tokens are accepted for.
    claims = await verifier.verify(
        make_token(aud=["login-application"]), audience="login-application"
    )

    assert claims["sub"] == "user-1"

    # A token for the project is not one for the login application.
    with pytest.raises(AuthenticationError):
        await verifier.verify(make_token(), audience="login-application")


async def test_token_signed_by_an_unknown_key_is_rejected(
    settings: SharedSettings, jwks_cache: FakeJWKSCache
) -> None:
    other_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    now = int(time.time())

    token = jwt.encode(
        {
            "iss": ISSUER,
            "sub": "user-1",
            "aud": [PROJECT_ID],
            "iat": now,
            "exp": now + 900,
        },
        other_key,
        algorithm="RS256",
        headers={"kid": KEY_ID},
    )

    with pytest.raises(AuthenticationError):
        await _verifier(settings, jwks_cache).verify(token)


async def test_malformed_token_is_rejected(
    settings: SharedSettings, jwks_cache: FakeJWKSCache
) -> None:
    with pytest.raises(AuthenticationError):
        await _verifier(settings, jwks_cache).verify("not-a-jwt")


async def test_token_without_required_claims_is_rejected(
    settings: SharedSettings,
    jwks_cache: FakeJWKSCache,
    rsa_private_key: rsa.RSAPrivateKey,
) -> None:
    token = jwt.encode(
        {"iss": ISSUER, "aud": [PROJECT_ID], "exp": int(time.time()) + 900},
        rsa_private_key,
        algorithm="RS256",
        headers={"kid": KEY_ID},
    )

    with pytest.raises(AuthenticationError):
        await _verifier(settings, jwks_cache).verify(token)


async def test_token_verifier_requires_zitadel_settings() -> None:
    with pytest.raises(ConfigurationError):
        TokenVerifier(SharedSettings())


# ------------------------------------------------------------------ JWKS cache


def _jwks_payload(private_key: rsa.RSAPrivateKey) -> dict[str, Any]:
    jwk = RSAAlgorithm.to_jwk(private_key.public_key(), as_dict=True)
    jwk.update({"kid": KEY_ID, "use": "sig", "alg": "RS256"})

    return {"keys": [jwk]}


def _jwks_transport(payload: dict[str, Any], counter: list[int]) -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        counter.append(1)

        return httpx.Response(200, json=payload)

    return httpx.MockTransport(handler)


@pytest.fixture
def patched_httpx(monkeypatch: pytest.MonkeyPatch):
    def _patch(payload: dict[str, Any], counter: list[int]) -> None:
        original = httpx.AsyncClient

        def factory(*args: Any, **kwargs: Any) -> httpx.AsyncClient:
            kwargs["transport"] = _jwks_transport(payload, counter)

            return original(*args, **kwargs)

        monkeypatch.setattr(httpx, "AsyncClient", factory)

    return _patch


async def test_jwks_cache_fetches_once_and_reuses(
    rsa_private_key: rsa.RSAPrivateKey, patched_httpx: Any
) -> None:
    counter: list[int] = []
    patched_httpx(_jwks_payload(rsa_private_key), counter)

    cache = JWKSCache(
        "https://zitadel.example/oauth/v2/keys",
        ttl_seconds=3600,
        min_refresh_seconds=3600,
    )

    await cache.get_signing_key(KEY_ID)
    await cache.get_signing_key(KEY_ID)

    assert len(counter) == 1


async def test_jwks_is_written_through_to_redis(
    rsa_private_key: rsa.RSAPrivateKey, patched_httpx: Any, fake_redis: FakeRedis
) -> None:
    counter: list[int] = []
    patched_httpx(_jwks_payload(rsa_private_key), counter)

    jwks_url = "https://zitadel.example/oauth/v2/keys"
    cache = JWKSCache(
        jwks_url,
        cache=CacheMaster(memory=MemoryCache(), redis=fake_redis_cache(fake_redis)),
        environment="prod",
        ttl_seconds=3600,
    )

    await cache.get_signing_key(KEY_ID)

    assert (
        fake_redis.ttls[
            f"gamer:prod:jwks:{hashlib.sha256(jwks_url.encode('utf-8')).hexdigest()[:16]}"
        ]
        == 3600
    )


async def test_cold_instance_loads_jwks_from_redis(
    rsa_private_key: rsa.RSAPrivateKey, patched_httpx: Any, fake_redis: FakeRedis
) -> None:
    counter: list[int] = []
    patched_httpx(_jwks_payload(rsa_private_key), counter)

    jwks_url = "https://zitadel.example/oauth/v2/keys"

    warm = JWKSCache(
        jwks_url,
        cache=CacheMaster(memory=MemoryCache(), redis=fake_redis_cache(fake_redis)),
        environment="prod",
    )
    await warm.get_signing_key(KEY_ID)

    cold = JWKSCache(
        jwks_url,
        cache=CacheMaster(memory=MemoryCache(), redis=fake_redis_cache(fake_redis)),
        environment="prod",
    )
    await cold.get_signing_key(KEY_ID)

    # ZITADEL was hit once, by the warm instance.
    assert len(counter) == 1


async def test_unknown_kid_bypasses_the_caches_and_refetches_from_zitadel(
    rsa_private_key: rsa.RSAPrivateKey, patched_httpx: Any, fake_redis: FakeRedis
) -> None:
    counter: list[int] = []
    patched_httpx(_jwks_payload(rsa_private_key), counter)

    cache = JWKSCache(
        "https://zitadel.example/oauth/v2/keys",
        cache=CacheMaster(memory=MemoryCache(), redis=fake_redis_cache(fake_redis)),
        min_refresh_seconds=0,
    )

    await cache.get_signing_key(KEY_ID)

    with pytest.raises(AuthenticationError):
        await cache.get_signing_key("rotated-key")

    # The rotation path went to ZITADEL rather than trusting a cached document.
    assert len(counter) == 2


async def test_only_one_of_fifty_cold_instances_fetches_the_jwks(
    rsa_private_key: rsa.RSAPrivateKey, patched_httpx: Any, fake_redis: FakeRedis
) -> None:
    counter: list[int] = []
    patched_httpx(_jwks_payload(rsa_private_key), counter)

    instances = [
        JWKSCache(
            "https://zitadel.example/oauth/v2/keys",
            cache=CacheMaster(memory=MemoryCache(), redis=fake_redis_cache(fake_redis)),
            lock_poll_interval_seconds=0.01,
        )
        for _ in range(50)
    ]

    keys = await asyncio.gather(
        *(instance.get_signing_key(KEY_ID) for instance in instances)
    )

    # A scale-out that cold-starts fifty instances at once costs ZITADEL one
    # JWKS fetch; the other forty-nine wait for its write to land in Redis.
    assert len(counter) == 1
    assert all(key is not None for key in keys)


async def test_jwks_redis_outage_falls_back_to_zitadel(
    rsa_private_key: rsa.RSAPrivateKey, patched_httpx: Any
) -> None:
    counter: list[int] = []
    patched_httpx(_jwks_payload(rsa_private_key), counter)

    cache = JWKSCache(
        "https://zitadel.example/oauth/v2/keys",
        cache=CacheMaster(
            memory=MemoryCache(), redis=fake_redis_cache(FakeRedis(fail=True))
        ),
    )

    assert await cache.get_signing_key(KEY_ID) is not None
    assert len(counter) == 1


async def test_jwks_cache_raises_for_unknown_kid(
    rsa_private_key: rsa.RSAPrivateKey, patched_httpx: Any
) -> None:
    counter: list[int] = []
    patched_httpx(_jwks_payload(rsa_private_key), counter)

    cache = JWKSCache("https://zitadel.example/oauth/v2/keys", min_refresh_seconds=3600)

    with pytest.raises(AuthenticationError):
        await cache.get_signing_key("rotated-key")


async def test_warm_up_swallows_transient_failures(
    settings: SharedSettings, monkeypatch: pytest.MonkeyPatch
) -> None:
    verifier = TokenVerifier(settings)

    async def failing_fetch() -> None:
        raise httpx.ConnectError("zitadel unreachable")

    monkeypatch.setattr(verifier.jwks_cache, "get_jwks", failing_fetch)

    await verifier.warm_up()


def test_accepted_audience_verification_is_enabled(settings: SharedSettings) -> None:
    assert CLIENT_ID in settings.zitadel_accepted_audiences


@pytest.mark.parametrize("kid", [None, "", " ", 123, []])
async def test_missing_or_invalid_kid_is_rejected_without_fetch(
    kid: Any, rsa_private_key: rsa.RSAPrivateKey, patched_httpx: Any
) -> None:
    counter: list[int] = []
    patched_httpx(_jwks_payload(rsa_private_key), counter)
    cache = JWKSCache("https://zitadel.example/oauth/v2/keys")

    with pytest.raises(AuthenticationError, match="kid"):
        await cache.get_signing_key(kid)

    assert counter == []


@pytest.mark.parametrize("use", ["sig", None, "enc"])
async def test_only_signing_or_unspecified_key_use_is_allowed(
    use: str | None, rsa_private_key: rsa.RSAPrivateKey, patched_httpx: Any
) -> None:
    payload = _jwks_payload(rsa_private_key)
    if use is None:
        payload["keys"][0].pop("use")
    else:
        payload["keys"][0]["use"] = use
    patched_httpx(payload, [])
    cache = JWKSCache("https://zitadel.example/oauth/v2/keys", min_refresh_seconds=3600)

    if use == "enc":
        with pytest.raises(AuthenticationError):
            await cache.get_signing_key(KEY_ID)
    else:
        assert await cache.get_signing_key(KEY_ID) is not None


async def test_encryption_key_cannot_shadow_signing_key_with_same_kid(
    rsa_private_key: rsa.RSAPrivateKey, patched_httpx: Any
) -> None:
    payload = _jwks_payload(rsa_private_key)
    encryption_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    encryption_jwk = _jwks_payload(encryption_key)["keys"][0]
    encryption_jwk["use"] = "enc"
    payload["keys"].insert(0, encryption_jwk)
    patched_httpx(payload, [])
    cache = JWKSCache("https://zitadel.example/oauth/v2/keys")

    key = await cache.get_signing_key(KEY_ID)

    assert key.public_numbers() == rsa_private_key.public_key().public_numbers()
