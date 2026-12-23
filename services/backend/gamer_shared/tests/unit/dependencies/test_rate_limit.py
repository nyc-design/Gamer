"""Rate limiting, against the in-memory fake from ``tests/rate_limit_helpers.py``.

Unit scope: the fake stands in for the Upstash REST client, and the accounting
inside ``upstash-ratelimit``'s Lua is the SDK's problem, not ours. What is
under test is this package's own contract -- the key namespace, the identifier
a request is counted under, the decision and headers a route hands back, and
what happens when Upstash is unreachable or unconfigured.
"""

from __future__ import annotations

import time
from unittest.mock import AsyncMock

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.testclient import TestClient
from gamer_shared.core.services import Service
from gamer_shared.core.settings import SharedSettings
from gamer_shared.dependencies.auth.permissions import Permission
from gamer_shared.dependencies.auth.principals import ServicePrincipal
from gamer_shared.dependencies.rate_limit import RateLimitPolicy, request_identifier
from gamer_shared.runtime import ServiceRuntime

from tests.rate_limit_helpers import RATE_LIMIT_PREFIX, FakeRedis, fake_rate_limiter
from tests.unit.auth.test_authorization_dependencies import stub_authorizer

SEARCH = RateLimitPolicy(name="search", max_requests=2, window_seconds=60)


def client_for(app: FastAPI) -> httpx.AsyncClient:
    """Drive the app in-process, over ASGI rather than a socket."""

    return httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://storage-api"
    )


async def test_requests_are_counted_per_identifier_under_the_shared_prefix() -> None:
    redis = FakeRedis()
    limiter = fake_rate_limiter(redis)

    first = await limiter.limit(SEARCH, "user:u1")

    assert any(
        key.startswith(f"{RATE_LIMIT_PREFIX}:search:user:u1:") for key in redis.store
    )

    assert first is not None
    assert (first.allowed, first.limit, first.remaining) == (True, 2, 1)
    assert first.reset_at > time.time()

    second = await limiter.limit(SEARCH, "user:u1")
    third = await limiter.limit(SEARCH, "user:u1")

    assert second is not None and (second.allowed, second.remaining) == (True, 0)
    assert third is not None and (third.allowed, third.remaining) == (False, 0)

    # Another caller has its own allowance -- one user cannot exhaust another.
    other = await limiter.limit(SEARCH, "user:u2")
    assert other is not None and other.allowed


async def test_each_policy_gets_its_own_bucket_and_one_built_limiter() -> None:
    redis = FakeRedis()
    limiter = fake_rate_limiter(redis)
    identify = RateLimitPolicy(name="identify", max_requests=2, window_seconds=60)

    await limiter.limit(SEARCH, "user:u1")
    await limiter.limit(SEARCH, "user:u1")

    # Spending the search allowance leaves the identify allowance untouched.
    decision = await limiter.limit(identify, "user:u1")
    assert decision is not None and decision.remaining == 1

    # Ratelimit's constructor mutates the client's telemetry header, so it is
    # built once per policy rather than per request.
    await limiter.limit(SEARCH, "user:u1")
    assert len(limiter._limiters) == 2  # pyright: ignore[reportPrivateUsage]


async def test_an_unreachable_or_unconfigured_upstash_admits_uncounted() -> None:
    # A limiter outage must not become an API outage.
    assert (
        await fake_rate_limiter(FakeRedis(fail=True)).limit(SEARCH, "user:u1") is None
    )

    # Unconfigured Upstash is the same answer: a per-instance tally would be
    # the limit multiplied by the instance count.
    assert await fake_rate_limiter(None).limit(SEARCH, "user:u1") is None


async def test_an_uncounted_request_advertises_no_quota() -> None:
    app = FastAPI()

    @app.get(
        "/search",
        dependencies=[
            Depends(
                fake_rate_limiter(FakeRedis(fail=True)).enforce(
                    SEARCH, identify=request_identifier
                )
            )
        ],
    )
    async def search() -> dict[str, bool]:  # pyright: ignore[reportUnusedFunction]
        return {"ok": True}

    async with client_for(app) as client:
        response = await client.get("/search")

    assert response.status_code == 200
    assert "RateLimit-Limit" not in response.headers


def test_each_service_counts_in_its_own_namespace() -> None:
    first = SharedSettings(SERVICE_NAME="client-api", ENV="prod")
    second = SharedSettings(SERVICE_NAME="storage-api", ENV="prod")

    assert first.rate_limit_key_prefix == "gamer:prod:client-api:ratelimit"
    assert first.rate_limit_key_prefix != second.rate_limit_key_prefix


async def test_an_unauthenticated_route_falls_back_to_the_request() -> None:
    app = FastAPI()

    @app.get("/identifier")
    async def read_identifier(request: Request) -> dict[str, str]:  # pyright: ignore[reportUnusedFunction]
        return {"identifier": request_identifier(request)}

    async with client_for(app) as client:
        # Caller-controlled identity headers must not select quota buckets.
        assert (
            await client.get("/identifier", headers={"X-User-Id": "u1"})
        ).json() == {"identifier": "ip:127.0.0.1"}

        # Raw forwarding headers are untrusted; proxy handling belongs to ASGI.
        assert (
            await client.get(
                "/identifier", headers={"X-Forwarded-For": "203.0.113.7, 10.0.0.1"}
            )
        ).json() == {"identifier": "ip:127.0.0.1"}


async def test_a_route_reports_its_quota_and_refuses_with_retry_after() -> None:
    redis = FakeRedis()

    async def get_principal() -> ServicePrincipal:
        return ServicePrincipal(
            subject="svc", service=Service.CLIENT_API, on_behalf_of="u1"
        )

    app = FastAPI()

    @app.get(
        "/search",
        dependencies=[
            Depends(
                fake_rate_limiter(redis, get_principal=get_principal).enforce(SEARCH)
            )
        ],
    )
    async def search() -> dict[str, bool]:  # pyright: ignore[reportUnusedFunction]
        return {"ok": True}

    async with client_for(app) as client:
        allowed = await client.get("/search")

        # Stamped on the way out even when the request passed, so a client can
        # slow down before it is refused rather than by being refused.
        assert allowed.status_code == 200
        assert allowed.headers["RateLimit-Limit"] == "2"
        assert allowed.headers["RateLimit-Remaining"] == "1"
        assert int(allowed.headers["RateLimit-Reset"]) > 0

        await client.get("/search")
        refused = await client.get("/search")

        assert refused.status_code == 429
        assert refused.headers["RateLimit-Remaining"] == "0"

        # Never zero: retrying immediately lands in the same closed window,
        # which is how a refused client becomes a busy loop.
        assert int(refused.headers["Retry-After"]) >= 1

    # Counted against the principal, not the connection.
    assert any(":search:user:u1:" in key for key in redis.store)


async def test_a_route_can_key_the_limit_on_something_else_entirely() -> None:
    limiter = fake_rate_limiter(FakeRedis())

    app = FastAPI()
    rate_limit = limiter.enforce(
        SEARCH, identify=lambda request: f"provider:{request.path_params['provider']}"
    )

    @app.get("/providers/{provider}/search", dependencies=[Depends(rate_limit)])
    async def search(provider: str) -> dict[str, str]:  # pyright: ignore[reportUnusedFunction]
        return {"provider": provider}

    async with client_for(app) as client:
        # A provider-wide quota is a property of the upstream account, not of
        # whoever happens to be calling.
        assert (await client.get("/providers/rd/search")).status_code == 200
        assert (await client.get("/providers/rd/search")).status_code == 200
        assert (await client.get("/providers/rd/search")).status_code == 429
        assert (await client.get("/providers/easynews/search")).status_code == 200


async def test_authentication_failure_does_not_spend_quota() -> None:
    redis = FakeRedis()
    app = FastAPI()

    async def unauthenticated():
        raise HTTPException(401)

    @app.get(
        "/search",
        dependencies=[
            Depends(
                fake_rate_limiter(redis, get_principal=unauthenticated).enforce(SEARCH)
            )
        ],
    )
    async def search():  # pyright: ignore[reportUnusedFunction]
        return {}

    async with client_for(app) as client:
        assert (await client.get("/search")).status_code == 401

    assert not redis.evals


async def test_aclose_closes_the_client() -> None:
    client = AsyncMock()
    limiter = fake_rate_limiter(None)
    limiter._client = client  # pyright: ignore[reportPrivateUsage]

    await limiter.aclose()

    client.close.assert_awaited_once()


async def test_runtime_closes_limiter_without_building_unused_components() -> None:
    runtime = ServiceRuntime(SharedSettings())
    limiter = AsyncMock()
    runtime.__dict__["rate_limiter"] = limiter

    await runtime.aclose()

    limiter.aclose.assert_awaited_once()
    assert "cache" not in runtime.__dict__


# ------------------------------------------------------- runtime factory shape


def test_enforce_is_keyed_on_the_runtime_principal_like_auth_guards() -> None:
    redis = FakeRedis()
    auth = stub_authorizer({"sub": "service-sub"})
    limiter = fake_rate_limiter(redis, get_principal=auth.get_principal)
    app = FastAPI()

    # Same shape as Depends(runtime.auth.require_permission(...)).
    @app.get("/search", dependencies=[Depends(limiter.enforce(SEARCH))])
    async def search():  # pyright: ignore[reportUnusedFunction]
        return {}

    client = TestClient(app)
    headers = {"Authorization": "Bearer service-token", "X-User-Id": "user-42"}

    assert client.get("/search", headers=headers).status_code == 200
    assert client.get("/search", headers=headers).status_code == 200
    assert client.get("/search", headers=headers).status_code == 429

    # Another user forwarded by the same service has its own bucket.
    assert (
        client.get("/search", headers={**headers, "X-User-Id": "user-43"}).status_code
        == 200
    )

    # Counted as the user the service acts for, never the connection.
    assert any(":search:user:user-42:" in key for key in redis.store)

    # No token: the auth guard refuses first and nothing is spent.
    evals_before = len(redis.evals)
    assert client.get("/search").status_code == 401
    assert len(redis.evals) == evals_before


def test_enforce_accepts_a_narrower_guard_and_stacks_with_it() -> None:
    redis = FakeRedis()
    auth = stub_authorizer({"sub": "service-sub"})
    limiter = fake_rate_limiter(redis, get_principal=auth.get_principal)
    guard = auth.require_permission(Permission.STORAGE_RESOLVE)  # client-api lacks this
    app = FastAPI()

    @app.get(
        "/internal",
        dependencies=[Depends(limiter.enforce(SEARCH, principal_dependency=guard))],
    )
    async def internal():  # pyright: ignore[reportUnusedFunction]
        return {}

    response = TestClient(app).get(
        "/internal", headers={"Authorization": "Bearer service-token"}
    )

    # 403 from the guard wins, and a forbidden caller spends no quota.
    assert response.status_code == 403
    assert redis.evals == []


def test_identify_keys_on_the_request_and_resolves_no_principal() -> None:
    redis = FakeRedis()
    limiter = fake_rate_limiter(redis)  # get_principal would fail if called
    app = FastAPI()

    @app.get(
        "/public",
        dependencies=[Depends(limiter.enforce(SEARCH, identify=request_identifier))],
    )
    async def public():  # pyright: ignore[reportUnusedFunction]
        return {}

    # No bearer token needed, keyed on the ASGI peer.
    assert TestClient(app).get("/public").status_code == 200
    assert any(":search:ip:" in key for key in redis.store)


def test_runtime_builds_the_limiter_on_its_own_principal_dependency(
    settings: SharedSettings,
) -> None:
    runtime = ServiceRuntime(settings)

    # Constructed like runtime.auth: the limiter *is* the factory.
    # A bound method is a new object per access but compares equal, which is
    # what FastAPI's dependency cache keys on.
    assert runtime.rate_limiter.get_principal == runtime.auth.get_principal
    assert runtime.rate_limiter is runtime.rate_limiter
