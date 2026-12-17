"""Third-party calls, against an ``httpx.MockTransport`` standing in for the provider."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable
from unittest.mock import AsyncMock

import httpx
import pytest
from gamer_shared.cache.cache_master import CacheMaster
from gamer_shared.core.settings import SharedSettings
from gamer_shared.http import external_requests as module
from gamer_shared.http.external_requests import ExternalRequests, Retry
from gamer_shared.runtime import ServiceRuntime

RD_API = "https://api.real-debrid.com/rest/1.0"

Handler = Callable[[httpx.Request], httpx.Response]


@pytest.fixture
def calls() -> list[httpx.Request]:
    return []


@pytest.fixture
def sleeps(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    waited: list[float] = []

    async def sleep(seconds: float) -> None:
        waited.append(seconds)

    monkeypatch.setattr(module.asyncio, "sleep", sleep)

    return waited


@pytest.fixture
async def make_external(
    cache_master: CacheMaster, calls: list[httpx.Request]
) -> AsyncIterator[Callable[[Handler], ExternalRequests]]:
    built: list[ExternalRequests] = []

    def make(handler: Handler) -> ExternalRequests:
        def recording(request: httpx.Request) -> httpx.Response:
            calls.append(request)

            return handler(request)

        requests = ExternalRequests(
            SharedSettings(SERVICE_NAME="storage-api"), cache_master
        )
        requests.client = httpx.AsyncClient(
            transport=httpx.MockTransport(recording), headers=requests.client.headers
        )
        built.append(requests)

        return requests

    yield make

    for requests in built:
        await requests.aclose()


def ok(request: httpx.Request) -> httpx.Response:
    return httpx.Response(200, json={"path": request.url.path})


def failing_then_ok(*statuses: int, headers: dict[str, str] | None = None) -> Handler:
    """Answer each status in turn, then 200."""

    remaining = list(statuses)

    def handler(request: httpx.Request) -> httpx.Response:
        if remaining:
            return httpx.Response(
                remaining.pop(0), headers=headers, json={"error": "busy"}
            )

        return ok(request)

    return handler


# ------------------------------------------------------------------- basics


async def test_a_call_carries_the_bearer_and_identifies_the_service(
    make_external, calls
) -> None:
    response = await make_external(ok).get(
        f"{RD_API}/torrents", bearer="rd-user-token", params={"limit": 100}
    )

    assert response.json() == {"path": "/rest/1.0/torrents"}
    assert str(calls[-1].url) == f"{RD_API}/torrents?limit=100"
    assert calls[-1].headers["Authorization"] == "Bearer rd-user-token"
    assert calls[-1].headers["User-Agent"] == "Gamer/storage-api"
    assert "X-User-Id" not in calls[-1].headers


async def test_other_auth_passes_through_untouched(make_external, calls) -> None:
    await make_external(ok).post(
        f"{RD_API}/torrents/addMagnet", data={"magnet": "m"}, headers={"X-Api-Key": "k"}
    )

    assert calls[-1].headers["X-Api-Key"] == "k"
    assert "Authorization" not in calls[-1].headers
    assert calls[-1].content == b"magnet=m"


async def test_without_retry_a_failure_raises_at_once(
    make_external, calls, sleeps
) -> None:
    with pytest.raises(httpx.HTTPStatusError) as error:
        await make_external(failing_then_ok(503)).get(f"{RD_API}/torrents")

    assert error.value.response.json() == {"error": "busy"}
    assert len(calls) == 1 and sleeps == []


async def test_a_stream_yields_before_the_body_is_read(make_external) -> None:
    external = make_external(
        lambda request: httpx.Response(200, content=b"chunk-1chunk-2")
    )

    async with external.stream("GET", "https://cdn.example/file") as response:
        assert (
            b"".join([chunk async for chunk in response.aiter_bytes()])
            == b"chunk-1chunk-2"
        )


# ------------------------------------------------------------------ retries


async def test_retry_backs_off_exponentially_then_succeeds(
    make_external, calls, sleeps, monkeypatch
) -> None:
    monkeypatch.setattr(
        module.random, "uniform", lambda low, high: high
    )  # take the jitter ceiling

    response = await make_external(failing_then_ok(502, 503)).get(
        f"{RD_API}/torrents", retry=Retry(base_delay=1)
    )

    assert response.status_code == 200
    assert len(calls) == 3
    assert sleeps == [1, 2]


async def test_a_rate_limit_waits_as_long_as_the_provider_says(
    make_external, sleeps
) -> None:
    external = make_external(failing_then_ok(429, headers={"Retry-After": "7"}))

    await external.get(f"{RD_API}/torrents", retry=Retry())

    assert sleeps == [7]


async def test_retry_after_is_capped_and_constant_backoff_is_flat(
    make_external, sleeps
) -> None:
    await make_external(failing_then_ok(429, headers={"Retry-After": "3600"})).get(
        f"{RD_API}/a", retry=Retry(max_delay=10)
    )
    await make_external(failing_then_ok(500, 500)).get(
        f"{RD_API}/b", retry=Retry(backoff="constant", base_delay=2)
    )

    assert sleeps == [10, 2, 2]


async def test_retry_gives_up_after_its_attempts(make_external, calls, sleeps) -> None:
    with pytest.raises(httpx.HTTPStatusError) as error:
        await make_external(failing_then_ok(503, 503, 503)).get(
            f"{RD_API}/torrents", retry=Retry(attempts=2)
        )

    assert error.value.response.status_code == 503
    assert len(calls) == 2 and len(sleeps) == 1


async def test_statuses_outside_the_policy_are_not_retried(
    make_external, calls
) -> None:
    with pytest.raises(httpx.HTTPStatusError):
        await make_external(failing_then_ok(404)).get(
            f"{RD_API}/torrents", retry=Retry()
        )

    assert len(calls) == 1


async def test_connection_errors_are_retried(make_external, calls, sleeps) -> None:
    failures = [httpx.ConnectError("refused")]

    def handler(request: httpx.Request) -> httpx.Response:
        if failures:
            raise failures.pop()

        return ok(request)

    assert (
        await make_external(handler).get(f"{RD_API}/torrents", retry=Retry())
    ).status_code == 200
    assert len(calls) == 2 and len(sleeps) == 1


# ------------------------------------------------------------------ caching


async def test_a_cached_response_is_reused_until_it_expires(
    make_external, calls
) -> None:
    external = make_external(ok)

    first = await external.get(f"{RD_API}/torrents", bearer="u1", cache_ttl=30)
    second = await external.get(f"{RD_API}/torrents", bearer="u1", cache_ttl=30)

    assert second.json() == first.json()
    assert second.headers["content-type"] == "application/json"
    assert len(calls) == 1


async def test_the_cache_never_crosses_users_or_queries(make_external, calls) -> None:
    external = make_external(ok)

    await external.get(f"{RD_API}/torrents", bearer="u1", cache_ttl=30)
    await external.get(f"{RD_API}/torrents", bearer="u2", cache_ttl=30)
    await external.get(
        f"{RD_API}/torrents", bearer="u1", params={"page": 2}, cache_ttl=30
    )
    await external.get(f"{RD_API}/torrents", headers={"X-Api-Key": "k"}, cache_ttl=30)

    assert len(calls) == 4


async def test_failures_and_uncached_calls_are_not_stored(make_external, calls) -> None:
    external = make_external(failing_then_ok(500))

    with pytest.raises(httpx.HTTPStatusError):
        await external.get(f"{RD_API}/torrents", cache_ttl=30)

    await external.get(f"{RD_API}/torrents", cache_ttl=30)
    await external.get(f"{RD_API}/torrents", cache_ttl=30)
    await external.get(f"{RD_API}/torrents")

    assert len(calls) == 3


async def test_callers_asking_for_the_same_thing_at_once_share_one_call(
    make_external,
) -> None:
    provider_calls: list[httpx.Request] = []

    async def slow(request: httpx.Request) -> httpx.Response:
        provider_calls.append(request)
        await asyncio.sleep(0.05)

        return ok(request)

    external = make_external(ok)
    await external.client.aclose()
    external.client = httpx.AsyncClient(transport=httpx.MockTransport(slow))

    responses = await asyncio.gather(
        *(
            external.get(f"{RD_API}/torrents", bearer="u1", cache_ttl=30)
            for _ in range(5)
        )
    )

    assert [response.json() for response in responses] == [
        {"path": "/rest/1.0/torrents"}
    ] * 5
    assert len(provider_calls) == 1


async def test_cached_responses_are_encrypted_in_redis(
    make_external, fake_redis
) -> None:
    await make_external(ok).get(f"{RD_API}/torrents", bearer="u1", cache_ttl=30)

    stored = [value for key, value in fake_redis.store.items() if ":external:" in key]

    assert stored and "torrents" not in stored[0]


# ------------------------------------------------------------------ runtime


async def test_runtime_builds_it_on_the_shared_cache_and_closes_it(
    settings: SharedSettings,
) -> None:
    runtime = ServiceRuntime(settings)
    assert "external_requests" not in runtime.__dict__
    assert runtime.external_requests.cache is runtime.cache

    await runtime.external_requests.aclose()
    client = AsyncMock()
    runtime.__dict__["external_requests"] = client
    await runtime.aclose()

    client.aclose.assert_awaited_once()
