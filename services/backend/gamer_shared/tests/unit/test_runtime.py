from __future__ import annotations

from gamer_shared.core.settings import SharedSettings
from gamer_shared.runtime import ServiceRuntime


async def test_runtime_wires_one_cache_into_inbound_and_outbound_auth(
    settings: SharedSettings,
) -> None:
    runtime = ServiceRuntime(settings)

    # A service holds one Redis connection, not one per consumer, and each
    # component is built once however often it is imported.
    assert runtime.token_provider.cache is runtime.cache
    assert runtime.verifier.jwks_cache._cache is runtime.cache  # type: ignore[attr-defined]
    assert runtime.auth.verifier is runtime.verifier
    assert runtime.auth is runtime.auth

    await runtime.aclose()


async def test_closing_an_unused_runtime_builds_nothing(
    settings: SharedSettings,
) -> None:
    runtime = ServiceRuntime(settings)

    await runtime.aclose()

    assert "cache" not in runtime.__dict__


async def test_idempotency_uses_runtime_cache_without_upstash(
    settings: SharedSettings,
) -> None:
    runtime = ServiceRuntime(
        settings.model_copy(
            update={
                "upstash_redis_rest_url": None,
                "upstash_redis_rest_token": None,
            }
        )
    )
    from unittest.mock import AsyncMock, patch

    from starlette.requests import Request

    request = Request(
        {"type": "http", "headers": [], "method": "POST", "path": "/items"}
    )
    with patch(
        "gamer_shared.runtime.check", new=AsyncMock(return_value=(None, None))
    ) as check:
        assert await runtime.idempotency_check(request) == (None, None)
        check.assert_awaited_once_with(runtime.cache, runtime.settings, request)
    with patch(
        "gamer_shared.runtime.store", new=AsyncMock(return_value=False)
    ) as store:
        assert await runtime.idempotency_store({"ok": True}, None) is False
        store.assert_awaited_once_with(
            runtime.cache, runtime.settings, {"ok": True}, None
        )
    assert not runtime.cache.redis_enabled
    await runtime.aclose()
