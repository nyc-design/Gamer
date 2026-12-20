"""Service-to-service calls through the token provider's real Authlib client.

Only the network is faked: ZITADEL's token endpoint and the callee share one
``httpx.MockTransport``, so the bearer token on the wire is the one actually
minted. Each mint returns a new token (``minted-1``, ``minted-2``, ...).
"""

from __future__ import annotations

from collections.abc import AsyncIterator

import httpx
import pytest
from authlib.integrations.httpx_client import AsyncOAuth2Client
from gamer_shared.cache.cache_master import CacheMaster
from gamer_shared.core.errors import ConfigurationError
from gamer_shared.core.services import Service
from gamer_shared.core.settings import SharedSettings
from gamer_shared.http import internal_transport
from gamer_shared.http.internal_transport import InternalTransport
from gamer_shared.http.token_provider import TokenProvider
from gamer_shared.middleware.request_context import request_id_var
from gamer_shared.runtime import ServiceRuntime

LIBRARY_URL = "https://library.internal"


@pytest.fixture
def calls() -> list[httpx.Request]:
    return []


@pytest.fixture
async def transport(
    settings: SharedSettings, cache_master: CacheMaster, calls: list[httpx.Request]
) -> AsyncIterator[InternalTransport]:
    mints = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal mints

        if request.url.path == "/oauth/v2/token":
            mints += 1

            return httpx.Response(
                200,
                json={
                    "access_token": f"minted-{mints}",
                    "token_type": "Bearer",
                    "expires_in": 3600,
                },
            )

        calls.append(request)
        token = request.headers["Authorization"]

        if request.url.path.endswith("/missing"):
            return httpx.Response(404, json={"detail": "Not found"})

        if request.url.path.endswith("/always-401") or (
            request.url.path.endswith("/revoked-first") and token == "Bearer minted-1"
        ):
            return httpx.Response(401, json={"detail": "Invalid token"})

        if request.url.path.endswith("/pages"):
            limit, offset = (
                int(request.url.params["limit"]),
                int(request.url.params["offset"]),
            )
            page = {
                "items": list(range(5))[offset : offset + limit],
                "total": 5,
                "limit": limit,
                "offset": offset,
            }

            return httpx.Response(
                200,
                json={"node": {}, "children": page}
                if request.url.params.get("nested")
                else page,
            )

        if request.url.path.endswith("/events"):
            return httpx.Response(
                200,
                content=b"data: 1\n\ndata: 2\n\n",
                headers={"Content-Type": "text/event-stream"},
            )

        return httpx.Response(200, json={"ok": True})

    configured = settings.model_copy(update={"library_api_url": f"{LIBRARY_URL}/"})
    provider = TokenProvider(
        configured,
        cache=cache_master,
        client=AsyncOAuth2Client(transport=httpx.MockTransport(handler)),
    )

    yield InternalTransport(configured, provider)

    await provider.aclose()


async def test_a_call_carries_the_service_token_and_the_acting_user(
    transport: InternalTransport, calls: list[httpx.Request]
) -> None:
    response = await transport.get(
        Service.LIBRARY_API,
        "/internal/items/1",
        on_behalf_of="user-42",
        params={"depth": 1},
    )

    assert response.json() == {"ok": True}

    request = calls[-1]
    assert str(request.url) == f"{LIBRARY_URL}/internal/items/1?depth=1"
    assert request.headers["Authorization"] == "Bearer minted-1"
    assert request.headers["X-User-Id"] == "user-42"
    assert "Idempotency-Key" not in request.headers
    assert (
        request.extensions["timeout"]["read"]
        == transport.settings.internal_http_timeout_seconds
    )


async def test_a_service_acting_for_itself_sends_no_user(
    transport: InternalTransport, calls: list[httpx.Request]
) -> None:
    await transport.post(Service.LIBRARY_API, "internal/rescan", json={"section": "s1"})

    assert calls[-1].method == "POST"
    assert "X-User-Id" not in calls[-1].headers


async def test_the_caller_chooses_the_idempotency_key(
    transport: InternalTransport, calls: list[httpx.Request]
) -> None:
    await transport.post(
        Service.LIBRARY_API,
        "/internal/jobs",
        json={},
        idempotency_key="parent-key:child-1",
    )

    assert calls[-1].headers["Idempotency-Key"] == "parent-key:child-1"


@pytest.mark.parametrize("header", ["Authorization", "x-user-id", "Idempotency-Key"])
async def test_identity_headers_cannot_be_passed_by_hand(
    transport: InternalTransport, calls: list[httpx.Request], header: str
) -> None:
    with pytest.raises(ValueError):
        await transport.get(
            Service.LIBRARY_API, "/internal/items/1", headers={header: "forged"}
        )

    assert calls == []


async def test_a_rejected_token_is_replaced_and_the_call_retried_once(
    transport: InternalTransport, calls: list[httpx.Request]
) -> None:
    response = await transport.post(
        Service.LIBRARY_API, "/internal/revoked-first", json={"a": 1}
    )

    assert response.json() == {"ok": True}
    assert [request.headers["Authorization"] for request in calls] == [
        "Bearer minted-1",
        "Bearer minted-2",
    ]
    assert calls[-1].content == calls[0].content

    # The fresh token is kept, so the next call does not mint again.
    await transport.get(Service.LIBRARY_API, "/internal/items/1")
    assert calls[-1].headers["Authorization"] == "Bearer minted-2"


async def test_bytes_are_sent_again_after_a_rejected_token(
    transport: InternalTransport, calls: list[httpx.Request]
) -> None:
    await transport.post(
        Service.LIBRARY_API,
        "/internal/revoked-first",
        content=b"save",
        headers={"Content-Type": "application/octet-stream"},
    )

    assert [request.content for request in calls] == [b"save", b"save"]
    assert calls[-1].headers["Content-Type"] == "application/octet-stream"


async def test_chunks_are_not_sent_again_after_a_rejected_token(
    transport: InternalTransport, calls: list[httpx.Request]
) -> None:
    async def chunks() -> AsyncIterator[bytes]:
        yield b"sa"
        yield b"ve"

    with pytest.raises(httpx.HTTPStatusError) as raised:
        await transport.post(
            Service.LIBRARY_API, "/internal/revoked-first", content=chunks()
        )

    assert raised.value.response.status_code == 401
    assert [request.content for request in calls] == [b"save"]

    # The rejected token was dropped, so the caller's second request passes.
    await transport.post(
        Service.LIBRARY_API, "/internal/revoked-first", content=chunks()
    )

    assert calls[-1].headers["Authorization"] == "Bearer minted-2"
    assert calls[-1].content == b"save"


async def test_a_second_401_raises(
    transport: InternalTransport, calls: list[httpx.Request]
) -> None:
    with pytest.raises(httpx.HTTPStatusError) as error:
        await transport.get(Service.LIBRARY_API, "/internal/always-401")

    assert error.value.response.status_code == 401
    assert len(calls) == 2


async def test_a_failed_call_raises_with_the_body_and_is_not_retried(
    transport: InternalTransport, calls: list[httpx.Request]
) -> None:
    with pytest.raises(httpx.HTTPStatusError) as error:
        await transport.delete(Service.LIBRARY_API, "/internal/items/missing")

    assert error.value.response.json() == {"detail": "Not found"}
    assert len(calls) == 1


async def test_a_stream_yields_before_the_body_is_read(
    transport: InternalTransport, calls: list[httpx.Request]
) -> None:
    async with transport.stream(
        Service.LIBRARY_API, "GET", "/internal/jobs/1/events", on_behalf_of="user-42"
    ) as response:
        assert response.headers["Content-Type"] == "text/event-stream"
        assert [line async for line in response.aiter_lines() if line] == [
            "data: 1",
            "data: 2",
        ]

    assert calls[-1].headers["X-User-Id"] == "user-42"


async def test_the_request_id_is_forwarded_and_cannot_be_forged(
    transport: InternalTransport, calls: list[httpx.Request]
) -> None:
    token = request_id_var.set("req-123")

    try:
        await transport.get(Service.LIBRARY_API, "/internal/items/1")

    finally:
        request_id_var.reset(token)

    assert calls[-1].headers["X-Request-Id"] == "req-123"

    with pytest.raises(ValueError):
        await transport.get(
            Service.LIBRARY_API, "/internal/items/1", headers={"X-Request-Id": "forged"}
        )


async def test_get_all_pages_walks_to_the_end(
    transport: InternalTransport,
    calls: list[httpx.Request],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(internal_transport, "MAX_LIMIT", 2)

    items = await transport.get_all_pages(
        Service.LIBRARY_API, "/pages", params={"kind": "file"}, on_behalf_of="user-42"
    )

    assert items == [0, 1, 2, 3, 4]
    assert [call.url.params["offset"] for call in calls] == ["0", "2", "4"]
    assert all(
        call.url.params["kind"] == "file" and call.headers["X-User-Id"] == "user-42"
        for call in calls
    )


async def test_get_all_pages_reads_a_page_nested_under_a_key(
    transport: InternalTransport,
) -> None:
    assert await transport.get_all_pages(
        Service.LIBRARY_API, "/pages", page_key="children", params={"nested": 1}
    ) == [0, 1, 2, 3, 4]


async def test_a_path_cannot_leave_the_service_host(
    transport: InternalTransport, calls: list[httpx.Request]
) -> None:
    await transport.get(Service.LIBRARY_API, "//evil.example/steal")

    assert calls[-1].url.host == "library.internal"


async def test_an_unconfigured_service_fails_before_any_request(
    transport: InternalTransport, calls: list[httpx.Request]
) -> None:
    with pytest.raises(ConfigurationError):
        await transport.get(Service.ARCADE_API, "/internal/sessions")

    assert calls == []


def test_the_runtime_shares_its_token_provider(settings: SharedSettings) -> None:
    runtime = ServiceRuntime(settings)

    assert runtime.internal_transport.token_provider is runtime.token_provider
