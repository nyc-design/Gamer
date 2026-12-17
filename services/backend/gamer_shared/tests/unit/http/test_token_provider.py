from __future__ import annotations

import asyncio
import hashlib
import json
import time
from typing import Any

import pytest
from cryptography.fernet import Fernet
from gamer_shared.cache.cache_master import CacheMaster
from gamer_shared.cache.memory_cache import MemoryCache
from gamer_shared.core.errors import AuthenticationError, ConfigurationError
from gamer_shared.core.settings import SharedSettings
from gamer_shared.http.token_provider import TokenProvider

from tests.helpers import (
    CACHE_ENCRYPTION_KEY,
    PROJECT_ID,
    FakeRedis,
    fake_redis_cache,
    make_cache_master,
    make_encryptor,
    namespaced,
    seal,
    unseal,
)


class RecordingClient:
    """Stands in for AsyncOAuth2Client — records fetch_token calls."""

    def __init__(self) -> None:
        self.token: dict[str, Any] | None = None
        self.scope: str | None = None
        self.calls: list[str] = []

    async def fetch_token(self, url: str, **kwargs: Any) -> dict[str, Any]:
        self.calls.append(kwargs.get("scope", ""))
        self.token = {
            "access_token": f"token-{len(self.calls)}",
            "expires_at": time.time() + 3600,
            "scope": kwargs.get("scope", ""),
        }

        return self.token


def _token_provider(settings: SharedSettings, cache: CacheMaster) -> TokenProvider:
    return TokenProvider(settings, cache=cache, client=RecordingClient())  # pyright: ignore[reportArgumentType]


def _token_key(settings: SharedSettings) -> str:
    scopes = " ".join(sorted(settings.zitadel_service_token_scopes))
    digest = hashlib.sha256(scopes.encode("utf-8")).hexdigest()[:16]

    return f"{settings.environment}:service-token:{settings.zitadel_client_id}:{digest}"


def lock_key(key: str) -> str:
    return f"{key}:lock"


@pytest.fixture
def token_provider(
    settings: SharedSettings, cache_master: CacheMaster
) -> TokenProvider:
    return _token_provider(settings, cache_master)


def test_token_provider_requires_zitadel_settings() -> None:
    with pytest.raises(ConfigurationError):
        TokenProvider(SharedSettings())


def test_build_scope_always_includes_the_project_audience(token_provider: Any) -> None:
    scope = token_provider.build_scope()

    assert scope == f"openid urn:zitadel:iam:org:project:id:{PROJECT_ID}:aud"


async def test_token_is_fetched_once_and_reused(token_provider: Any) -> None:
    await token_provider.authorize()
    await token_provider.authorize()

    assert len(token_provider.client.calls) == 1


async def test_token_is_refreshed_before_it_expires(
    token_provider: Any, settings: SharedSettings
) -> None:
    await token_provider.authorize()

    # Inside the refresh margin (default 300s), in both tiers — must not be reused.
    token_provider.client.token["expires_at"] = time.time() + 60
    await token_provider.cache.delete(_token_key(settings))

    await token_provider.authorize()

    assert len(token_provider.client.calls) == 2


async def test_access_token_returns_the_bearer_string(token_provider: Any) -> None:
    assert await token_provider.access_token() == "token-1"


async def test_access_token_raises_when_zitadel_returns_nothing(
    token_provider: Any,
) -> None:
    async def empty_fetch(url: str, **kwargs: Any) -> dict[str, Any]:
        token_provider.client.token = {}

        return {}

    token_provider.client.fetch_token = empty_fetch  # type: ignore[method-assign]

    with pytest.raises(AuthenticationError):
        await token_provider.access_token()


# ------------------------------------------------------------------ caching


async def test_minted_token_is_written_through_to_redis(
    settings: SharedSettings, fake_redis: FakeRedis, cache_master: CacheMaster
) -> None:
    auth = _token_provider(settings, cache_master)

    await auth.authorize()

    key = _token_key(settings)

    assert unseal(fake_redis.store[namespaced(key)])["access_token"] == "token-1"
    # TTL keeps the entry inside the refresh margin (3600 - 300).
    assert 3290 <= fake_redis.ttls[namespaced(key)] <= 3300


async def test_cold_instance_reuses_the_token_from_redis(
    settings: SharedSettings, fake_redis: FakeRedis
) -> None:
    warm = _token_provider(settings, make_cache_master(fake_redis))
    await warm.authorize()

    # New Cloud Run instance: empty process memory, same Redis.
    cold = _token_provider(settings, make_cache_master(fake_redis))
    token = await cold.authorize()

    assert cold.client.calls == []  # type: ignore[attr-defined]
    assert token["access_token"] == "token-1"
    assert cold.client.token["access_token"] == "token-1"  # type: ignore[index]


async def test_memory_tier_is_backfilled_after_a_redis_hit(
    settings: SharedSettings, fake_redis: FakeRedis
) -> None:
    warm = _token_provider(settings, make_cache_master(fake_redis))
    await warm.authorize()

    cache = make_cache_master(fake_redis)
    cold = _token_provider(settings, cache)

    await cold.authorize()
    fake_redis.gets.clear()

    assert await cache.memory.get(_token_key(settings)) is not None
    assert fake_redis.gets == []


async def test_expired_cached_token_is_not_reused(
    settings: SharedSettings, fake_redis: FakeRedis
) -> None:
    key = _token_key(settings)
    fake_redis.store[namespaced(key)] = seal(
        {"access_token": "stale", "expires_at": time.time() - 10}
    )

    auth = _token_provider(settings, make_cache_master(fake_redis))
    token = await auth.authorize()

    assert token["access_token"] == "token-1"


async def test_cached_token_inside_the_refresh_margin_is_not_reused(
    settings: SharedSettings, fake_redis: FakeRedis
) -> None:
    key = _token_key(settings)
    fake_redis.store[namespaced(key)] = seal(
        {"access_token": "almost-stale", "expires_at": time.time() + 60}
    )

    auth = _token_provider(settings, make_cache_master(fake_redis))
    token = await auth.authorize()

    assert token["access_token"] == "token-1"


async def test_redis_outage_falls_back_to_zitadel(settings: SharedSettings) -> None:
    auth = _token_provider(settings, make_cache_master(FakeRedis(fail=True)))

    token = await auth.authorize()

    assert token["access_token"] == "token-1"


# --------------------------------------------------------------- encryption


async def test_redis_never_holds_a_readable_bearer_token(
    settings: SharedSettings, fake_redis: FakeRedis
) -> None:
    auth = _token_provider(settings, make_cache_master(fake_redis))

    await auth.authorize()

    stored = fake_redis.store[namespaced(_token_key(settings))]

    assert "token-1" not in stored
    assert stored.startswith("gAAAAA")  # Fernet token version byte

    with pytest.raises(ValueError):
        json.loads(stored)


async def test_token_is_not_cached_in_redis_without_an_encryption_key(
    settings: SharedSettings, fake_redis: FakeRedis
) -> None:
    auth = _token_provider(settings, make_cache_master(fake_redis, encrypted=False))

    await auth.authorize()

    # The lock was taken and released; the credential itself was never written.
    assert fake_redis.store == {}
    assert fake_redis.sets == [namespaced(lock_key(_token_key(settings)))]


async def test_rotated_encryption_key_is_treated_as_a_miss(
    settings: SharedSettings, fake_redis: FakeRedis
) -> None:
    warm = _token_provider(settings, make_cache_master(fake_redis))
    await warm.authorize()

    # The key that wrote the entry has been dropped from the list, so the old
    # envelope is unreadable and the rotation self-heals into a refetch.
    rotated = make_encryptor(Fernet.generate_key().decode())
    cold = _token_provider(
        settings,
        CacheMaster(
            memory=MemoryCache(), redis=fake_redis_cache(fake_redis, encryptor=rotated)
        ),
    )

    token = await cold.authorize()

    assert len(cold.client.calls) == 1  # type: ignore[attr-defined]
    assert token["access_token"] == "token-1"


async def test_a_cached_token_still_decrypts_during_a_rotation(
    settings: SharedSettings, fake_redis: FakeRedis
) -> None:
    warm = _token_provider(settings, make_cache_master(fake_redis))
    await warm.authorize()

    # Mid-rotation: the new key leads, the key that wrote the entry trails.
    rotating = make_encryptor(
        f"{Fernet.generate_key().decode()},{CACHE_ENCRYPTION_KEY}"
    )
    cold = _token_provider(
        settings,
        CacheMaster(
            memory=MemoryCache(), redis=fake_redis_cache(fake_redis, encryptor=rotating)
        ),
    )

    token = await cold.authorize()

    assert cold.client.calls == []  # type: ignore[attr-defined]
    assert token["access_token"] == "token-1"


# ------------------------------------------------------------ single flight


async def test_only_one_of_fifty_cold_instances_mints(
    settings: SharedSettings, fake_redis: FakeRedis
) -> None:
    instances = [
        _token_provider(settings, make_cache_master(fake_redis)) for _ in range(50)
    ]

    await asyncio.gather(*(instance.authorize() for instance in instances))

    minted = [instance for instance in instances if instance.client.calls]  # type: ignore[attr-defined]

    assert len(minted) == 1
    assert all(
        instance.client.token["access_token"] == "token-1" for instance in instances
    )  # type: ignore[index]


async def test_the_lock_is_released_after_minting(
    settings: SharedSettings, fake_redis: FakeRedis
) -> None:
    auth = _token_provider(settings, make_cache_master(fake_redis))

    await auth.authorize()

    assert namespaced(lock_key(_token_key(settings))) not in fake_redis.store


async def test_the_lock_is_released_when_minting_fails(
    settings: SharedSettings, fake_redis: FakeRedis
) -> None:
    auth = _token_provider(settings, make_cache_master(fake_redis))

    async def failing_fetch(url: str, **kwargs: Any) -> dict[str, Any]:
        raise RuntimeError("zitadel unavailable")

    auth.client.fetch_token = failing_fetch  # type: ignore[method-assign]

    with pytest.raises(RuntimeError):
        await auth.authorize()

    assert namespaced(lock_key(_token_key(settings))) not in fake_redis.store


async def test_a_waiting_instance_errors_out_when_the_holder_never_publishes(
    settings: SharedSettings, fake_redis: FakeRedis
) -> None:
    impatient = settings.model_copy(
        update={
            "cache_lock_wait_seconds": 0.2,
            "cache_lock_poll_interval_seconds": 0.05,
        }
    )

    # Someone else holds the lock, never writes a token, and never lets go.
    fake_redis.store[namespaced(lock_key(_token_key(impatient)))] = "another-instance"

    auth = _token_provider(impatient, make_cache_master(fake_redis))

    with pytest.raises(AuthenticationError, match="Timed out"):
        await auth.authorize()

    assert auth.client.calls == []  # type: ignore[attr-defined]


async def test_a_waiting_instance_takes_over_an_abandoned_lock(
    settings: SharedSettings, fake_redis: FakeRedis
) -> None:
    impatient = settings.model_copy(
        update={
            "cache_lock_wait_seconds": 1.0,
            "cache_lock_poll_interval_seconds": 0.01,
        }
    )
    lock = namespaced(lock_key(_token_key(impatient)))

    # The holder died mid-fetch; its lock lingers until the TTL lapses.
    fake_redis.store[lock] = "an-instance-that-died"

    async def lapse() -> None:
        await asyncio.sleep(0.05)
        del fake_redis.store[lock]

    auth = _token_provider(impatient, make_cache_master(fake_redis))

    task = asyncio.create_task(lapse())
    token = await auth.authorize()
    await task

    assert len(auth.client.calls) == 1  # type: ignore[attr-defined]
    assert token["access_token"] == "token-1"
    assert lock not in fake_redis.store


async def test_a_waiting_instance_reuses_the_token_the_holder_publishes(
    settings: SharedSettings, fake_redis: FakeRedis
) -> None:
    holder = _token_provider(settings, make_cache_master(fake_redis))
    waiter = _token_provider(settings, make_cache_master(fake_redis))

    minting = asyncio.Event()
    mint = holder.client.fetch_token  # type: ignore[attr-defined]

    async def slow_fetch(url: str, **kwargs: Any) -> dict[str, Any]:
        minting.set()
        await asyncio.sleep(0.1)

        return await mint(url, **kwargs)

    holder.client.fetch_token = slow_fetch  # type: ignore[method-assign]

    task = asyncio.create_task(holder.authorize())
    await minting.wait()

    token = await waiter.authorize()
    await task

    assert waiter.client.calls == []  # type: ignore[attr-defined]
    assert token["access_token"] == "token-1"


@pytest.mark.parametrize(
    "expiry", [None, "invalid", [], {}, float("inf"), float("nan")]
)
def test_unknown_or_malformed_expiry_is_not_usable(
    token_provider: Any, expiry: Any
) -> None:
    token = {
        "access_token": "cached",
        "scope": token_provider.build_scope(),
        "expires_at": expiry,
        "expires_in": 3600,
    }

    assert not token_provider._token_is_usable(
        token, token_provider.settings.zitadel_service_token_scopes
    )
    assert token["expires_at"] is expiry


def test_expiry_normalization_does_not_mutate_cached_token(token_provider: Any) -> None:
    expiry = str(int(time.time()) + 3600)
    token = {
        "access_token": "cached",
        "scope": token_provider.build_scope(),
        "expires_at": expiry,
    }

    assert token_provider._token_is_usable(
        token, token_provider.settings.zitadel_service_token_scopes
    )
    assert token["expires_at"] == expiry


async def test_invalidate_drops_only_the_rejected_token(token_provider: Any) -> None:
    await token_provider.authorize()

    # Another instance already replaced the token this one was rejected with:
    # the current token is kept rather than minted again.
    await token_provider.invalidate("token-from-elsewhere")
    assert (await token_provider.authorize())["access_token"] == "token-1"

    # The token actually rejected is gone from both tiers, so the next call mints.
    await token_provider.invalidate("token-1")
    assert (await token_provider.authorize())["access_token"] == "token-2"
    assert len(token_provider.client.calls) == 2


@pytest.mark.parametrize("margin", [10, 300])
async def test_real_client_does_not_mint_outside_distributed_lock(
    settings: SharedSettings, cache_master: CacheMaster, margin: int
) -> None:
    import httpx
    from authlib.integrations.base_client.errors import InvalidTokenError
    from authlib.integrations.httpx_client import AsyncOAuth2Client

    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if request.url.path == "/oauth/v2/token":
            return httpx.Response(
                200,
                json={
                    "access_token": "minted",
                    "token_type": "Bearer",
                    "expires_in": 3600,
                },
            )
        return httpx.Response(200)

    configured = settings.model_copy(
        update={"service_token_refresh_margin_seconds": margin}
    )
    async with AsyncOAuth2Client(
        client_id=configured.zitadel_client_id,
        client_secret=configured.zitadel_client_secret,
        token_endpoint=configured.zitadel_token_url,
        grant_type="client_credentials",
        transport=httpx.MockTransport(handler),
    ) as client:
        auth = TokenProvider(configured, cache=cache_master, client=client)
        await auth.authorize()
        await client.get("https://library.example/resource")
        assert requests[-1].headers["authorization"] == "Bearer minted"
        assert client.leeway == margin
        # In particular a margin below Authlib's default 60 seconds must not
        # cause request-time expiry while the provider still considers it live.
        client.token["expires_at"] = int(time.time()) + margin + 10
        await client.get("https://library.example/resource")
        client.token["expires_at"] = int(time.time()) + margin - 1
        client.token["refresh_token"] = "must-not-refresh-independently"
        count = len(requests)

        with pytest.raises(InvalidTokenError):
            await client.get("https://library.example/resource")

        assert len(requests) == count
        # authorize can recover via the still-live encrypted cache entry.
        await auth.authorize()
        await client.get("https://library.example/resource")
        assert (
            len(
                [
                    request
                    for request in requests
                    if request.url.path == "/oauth/v2/token"
                ]
            )
            == 1
        )
