from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import StreamingResponse
from fastapi.testclient import TestClient
from gamer_shared.cache.cache_master import CacheMaster
from gamer_shared.core.settings import SharedSettings
from gamer_shared.dependencies.idempotency import check, store
from gamer_shared.runtime import ServiceRuntime
from pydantic import BaseModel

from tests.helpers import FakeRedis, make_cache_master

HEADERS = {"Idempotency-Key": "key-1"}


def build_app(cache=None, work=None):
    runtime = ServiceRuntime(SharedSettings())
    runtime.cache = cache if cache is not None else make_cache_master(FakeRedis())
    ran = []

    async def guard(request: Request):
        ran.append("guard")
        if request.headers.get("x-block"):
            raise HTTPException(403)
        if not request.headers.get("x-anonymous"):
            # Test-only identities; production must derive these from verified tokens.
            request.state.principal = SimpleNamespace(
                subject=request.headers.get("x-test-subject", "alice"),
                on_behalf_of=request.headers.get("x-test-user"),
            )

    router = APIRouter(dependencies=[Depends(guard)])

    @router.post("/items")
    async def endpoint(request: Request, payload: dict):
        value, owner = await runtime.idempotency_check(request)
        if value is not None:
            return value
        ran.append("endpoint")
        value = await work() if work else {"created": ran.count("endpoint")}
        published = await runtime.idempotency_store(value, owner)
        ran.append(published)
        return value

    app = FastAPI()
    app.include_router(router)
    return app, ran


def make_request(
    *,
    key="key-1",
    body=b"{}",
    query=b"",
    content_type="application/json",
    subject="alice",
    delegated=None,
    method="POST",
    path="/items",
):
    headers = [(b"content-type", content_type.encode())]
    if key is not None:
        headers.append((b"idempotency-key", key.encode()))

    async def receive():
        return {"type": "http.request", "body": body, "more_body": False}

    request = Request(
        {
            "type": "http",
            "method": method,
            "path": path,
            "headers": headers,
            "query_string": query,
        },
        receive,
    )
    if subject:
        request.state.principal = SimpleNamespace(
            subject=subject, on_behalf_of=delegated
        )
    return request


@pytest.mark.parametrize("backend", ["redis", "memory", "outage"])
def test_explicit_route_replay_and_cache_fallback(backend):
    fake = FakeRedis(fail=backend == "outage")
    cache = CacheMaster() if backend == "memory" else make_cache_master(fake)
    app, ran = build_app(cache)
    with TestClient(app) as client:
        first = client.post("/items", json={}, headers=HEADERS)
        reads = len(fake.gets)
        second = client.post("/items", json={}, headers=HEADERS)
    assert first.status_code == second.status_code == 200
    assert first.json() == second.json() == {"created": 1}
    assert ran == ["guard", "endpoint", True, "guard"]
    assert len(fake.gets) == reads  # Replay is served from memory.


def test_optional_key_and_auth_before_replay():
    app, ran = build_app()
    with TestClient(app) as client:
        for _ in range(2):
            assert (
                client.post("/items", json={}, headers={"x-anonymous": "1"}).status_code
                == 200
            )
        assert client.post("/items", json={}, headers=HEADERS).status_code == 200
        assert (
            client.post(
                "/items", json={}, headers={**HEADERS, "x-block": "1"}
            ).status_code
            == 403
        )
        assert (
            client.post(
                "/items",
                json={},
                headers={**HEADERS, "x-anonymous": "1", "X-User-Id": "alice"},
            ).status_code
            == 401
        )
    assert ran.count("endpoint") == 3


@pytest.mark.parametrize(
    "change",
    [
        {"body": b'{"changed":true}'},
        {"query": b"page=2"},
        {"content_type": "text/plain"},
    ],
)
async def test_request_fingerprint_mismatch(change):
    cache, settings = CacheMaster(), SharedSettings()
    _, owner = await check(cache, settings, make_request())
    assert await store(cache, settings, {"ok": True}, owner) is True
    with pytest.raises(HTTPException, match="payload mismatch") as error:
        await check(cache, settings, make_request(**change))
    assert error.value.status_code == 409


@pytest.mark.parametrize(
    "change",
    [
        {"subject": "bob"},
        {"delegated": "one"},
        {"delegated": "two"},
        {"method": "PUT"},
        {"path": "/other"},
        {"key": "key-2"},
    ],
)
async def test_identity_and_request_key_parts(change):
    cache, settings = CacheMaster(), SharedSettings()
    _, owner = await check(cache, settings, make_request())
    assert await store(cache, settings, {"ok": True}, owner)
    value, other = await check(cache, settings, make_request(**change))
    assert value is None and other is not None
    assert other.key != owner.key


@pytest.mark.parametrize(
    "field,value", [("environment", "prod"), ("service_name", "other-api")]
)
async def test_runtime_key_parts(field, value):
    cache, settings = CacheMaster(), SharedSettings()
    _, owner = await check(cache, settings, make_request())
    assert await store(cache, settings, {"ok": True}, owner)
    changed = settings.model_copy(update={field: value})
    result, other = await check(cache, changed, make_request())
    assert result is None and other is not None and other.key != owner.key


async def test_contention_and_frozen_owner():
    cache, settings = CacheMaster(), SharedSettings()
    _, owner = await check(cache, settings, make_request())
    with pytest.raises(FrozenInstanceError):
        owner.key = "changed"
    with pytest.raises(HTTPException, match="still in flight") as error:
        await check(cache, settings, make_request())
    assert error.value.status_code == 409


async def test_cache_exception_is_best_effort():
    settings = SharedSettings()
    cache = CacheMaster()
    cache.get_or_acquire_lock = AsyncMock(side_effect=RuntimeError("unavailable"))
    assert await check(cache, settings, make_request()) == (None, None)
    cache = CacheMaster()
    _, owner = await check(cache, settings, make_request())
    cache.set_and_release_lock = AsyncMock(side_effect=RuntimeError("unavailable"))
    assert await store(cache, settings, {"ok": True}, owner) is False


def test_publication_failure_never_fails_route():
    cache = CacheMaster()
    cache.set_and_release_lock = AsyncMock(side_effect=RuntimeError("unavailable"))
    app, ran = build_app(cache)
    with TestClient(app) as client:
        response = client.post("/items", json={}, headers=HEADERS)
    assert response.status_code == 200 and response.json() == {"created": 1}
    assert ran[-1] is False


async def test_model_json_encoding_record_shape_and_ttl():
    class Item(BaseModel):
        created_at: datetime

    cache, settings = CacheMaster(), SharedSettings()
    _, owner = await check(cache, settings, make_request())
    value = Item(created_at=datetime(2026, 1, 1, tzinfo=UTC))
    assert await store(cache, settings, value, owner) is True
    result, replay_owner = await check(cache, settings, make_request())
    assert result == {"created_at": "2026-01-01T00:00:00Z"} and replay_owner is None
    record, ttl = await cache.get(owner.key)
    assert record == {"fingerprint": owner.fingerprint, "value": result}
    assert (
        settings.idempotency_ttl_seconds - 2 < ttl <= settings.idempotency_ttl_seconds
    )


@pytest.mark.parametrize("value", [False, 0, "", [], {}])
async def test_falsey_values_are_replayed(value):
    cache, settings = CacheMaster(), SharedSettings()
    _, owner = await check(cache, settings, make_request())
    assert await store(cache, settings, value, owner) is True
    assert await check(cache, settings, make_request()) == (value, None)


async def test_skipped_and_unsupported_values():
    cache, settings = CacheMaster(), SharedSettings()
    cache.set_and_release_lock = AsyncMock()
    assert await store(cache, settings, {"ok": True}, None) is False
    _, owner = await check(cache, settings, make_request())
    for value in [
        None,
        Response(),
        StreamingResponse(iter([b"x"])),
        float("nan"),
        object(),
    ]:
        assert await store(cache, settings, value, owner) is False
    cache.set_and_release_lock.assert_not_awaited()


def test_route_exception_leaves_lock_until_ttl(monkeypatch):
    import gamer_shared.cache.memory_cache as memory_module

    clock = [100.0]
    monkeypatch.setattr(memory_module.time, "monotonic", lambda: clock[0])

    async def fail():
        raise HTTPException(503, "business failure")

    app, ran = build_app(CacheMaster(), work=fail)
    with TestClient(app) as client:
        assert client.post("/items", json={}, headers=HEADERS).status_code == 503
        assert client.post("/items", json={}, headers=HEADERS).status_code == 409
        clock[0] += SharedSettings().cache_lock_ttl_seconds + 1
        assert client.post("/items", json={}, headers=HEADERS).status_code == 503
    assert ran.count("endpoint") == 2


async def test_expired_owner_cannot_publish_over_successor(monkeypatch):
    import gamer_shared.cache.memory_cache as memory_module

    clock = [100.0]
    monkeypatch.setattr(memory_module.time, "monotonic", lambda: clock[0])
    cache, settings = CacheMaster(), SharedSettings()
    _, old = await check(cache, settings, make_request())
    clock[0] += settings.cache_lock_ttl_seconds + 1
    _, current = await check(cache, settings, make_request())
    assert await store(cache, settings, {"old": True}, old) is False
    assert await store(cache, settings, {"new": True}, current) is True
    assert await check(cache, settings, make_request()) == ({"new": True}, None)


@pytest.mark.parametrize("key", ["", " ", "x" * 257])
async def test_invalid_keys(key):
    with pytest.raises(HTTPException) as error:
        await check(CacheMaster(), SharedSettings(), make_request(key=key))
    assert error.value.status_code == 400


async def test_value_namespace_ignores_legacy_response_records():
    cache, settings = CacheMaster(), SharedSettings()
    _, owner = await check(cache, settings, make_request())
    assert owner.key.startswith(
        f"{settings.environment}:idempotency-value:{settings.service_name}:"
    )
    legacy_key = owner.key.replace(":idempotency-value:", ":idempotency:", 1)
    await cache.set(
        legacy_key, {"fingerprint": "legacy", "body": "e30=", "status_code": 200}, 60
    )
    assert await store(cache, settings, {"ok": True}, owner) is True
    assert await check(cache, settings, make_request()) == ({"ok": True}, None)
    assert (await cache.get(legacy_key))[0]["fingerprint"] == "legacy"
