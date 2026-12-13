"""Shared middleware on a real FastAPI app, driven through TestClient."""

from __future__ import annotations

import httpx
import pytest
import structlog
from fastapi import Depends, FastAPI, HTTPException
from fastapi.testclient import TestClient
from gamer_shared.core.errors import (
    AuthenticationError,
    AuthorizationError,
    ConfigurationError,
)
from gamer_shared.middleware import install_middleware, request_id_var
from structlog.testing import capture_logs

from tests.unit.auth.test_authorization_dependencies import stub_authorizer


def upstream_error(
    status: int,
    url: str = "https://api.real-debrid.com/rest/1.0/torrents?api_key=secret",
    headers: dict[str, str] | None = None,
) -> httpx.HTTPStatusError:
    request = httpx.Request("GET", url)

    return httpx.HTTPStatusError(
        "failed",
        request=request,
        response=httpx.Response(status, headers=headers, request=request),
    )


@pytest.fixture
def app() -> FastAPI:
    app = FastAPI()
    install_middleware(app)
    auth = stub_authorizer({"sub": "service-sub"})

    @app.get("/context")
    async def context(_principal=Depends(auth.get_principal)):  # pyright: ignore[reportUnusedFunction]
        return {
            "bound": structlog.contextvars.get_contextvars(),
            "var": request_id_var.get(),
        }

    @app.get("/raise/{kind}")
    async def raise_(kind: str):  # pyright: ignore[reportUnusedFunction]
        errors: dict[str, Exception] = {
            "authentication": AuthenticationError("expired"),
            "authorization": AuthorizationError("nope"),
            "configuration": ConfigurationError("ZITADEL_ISSUER is not configured"),
            "upstream-404": upstream_error(404),
            "upstream-429": upstream_error(429, headers={"Retry-After": "12"}),
            "upstream-401": upstream_error(401),
            "upstream-500": upstream_error(500),
            "timeout": httpx.ReadTimeout(
                "slow", request=httpx.Request("GET", "https://tmdb.example/3/search")
            ),
            "connect": httpx.ConnectError(
                "refused", request=httpx.Request("GET", "https://tmdb.example/3/search")
            ),
            "bug": RuntimeError("secret internal detail"),
            "http": HTTPException(409, "Already exists"),
        }
        raise errors[kind]

    return app


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    return TestClient(app, raise_server_exceptions=False)


# ---------------------------------------------------------------- request id


def test_a_request_id_is_generated_bound_and_echoed(client: TestClient) -> None:
    response = client.get("/context", headers={"Authorization": "Bearer t"})
    body = response.json()

    request_id = response.headers["X-Request-Id"]
    assert len(request_id) == 32
    assert body["var"] == request_id
    assert body["bound"]["request_id"] == request_id
    assert body["bound"]["actor"] == "service:client-api"


def test_a_well_formed_incoming_id_is_kept_and_a_bad_one_replaced(
    client: TestClient,
) -> None:
    assert (
        client.get("/raise/http", headers={"X-Request-Id": "edge-abc.123"}).headers[
            "X-Request-Id"
        ]
        == "edge-abc.123"
    )
    assert (
        client.get(
            "/raise/http", headers={"X-Request-Id": "bad id\nwith newline"}
        ).headers["X-Request-Id"]
        != "bad id"
    )
    assert (
        len(
            client.get("/raise/http", headers={"X-Request-Id": "x" * 500}).headers[
                "X-Request-Id"
            ]
        )
        == 32
    )


def test_requests_do_not_share_context(client: TestClient) -> None:
    first = client.get("/context", headers={"Authorization": "Bearer t"}).json()[
        "bound"
    ]["request_id"]
    second = client.get("/context", headers={"Authorization": "Bearer t"}).json()[
        "bound"
    ]["request_id"]

    assert first != second


# --------------------------------------------------------------- access logs


def test_one_access_line_per_request_without_the_query(client: TestClient) -> None:
    with capture_logs() as logs:
        client.get("/raise/http?token=secret")

    lines = [log for log in logs if log["event"] == "Request completed"]

    assert len(lines) == 1
    assert lines[0]["path"] == "/raise/http"
    assert lines[0]["status"] == 409
    assert lines[0]["method"] == "GET"
    assert lines[0]["duration_ms"] >= 0
    assert "secret" not in repr(lines[0])


def test_an_unhandled_error_is_logged_as_a_500(client: TestClient) -> None:
    with capture_logs() as logs:
        client.get("/raise/bug")

    access = next(log for log in logs if log["event"] == "Request completed")
    assert access["status"] == 500 and access["log_level"] == "warning"


# ---------------------------------------------------------- error responses


@pytest.mark.parametrize(
    ("kind", "status", "detail"),
    [
        ("authentication", 401, "Not authenticated"),
        ("authorization", 403, "Forbidden"),
        ("configuration", 500, "Internal server error"),
        ("upstream-404", 404, "Not found"),
        ("upstream-429", 503, "Upstream rate limited: api.real-debrid.com"),
        ("upstream-401", 502, "Upstream error: api.real-debrid.com"),
        ("upstream-500", 502, "Upstream error: api.real-debrid.com"),
        ("timeout", 504, "Upstream timed out: tmdb.example"),
        ("connect", 502, "Upstream unreachable: tmdb.example"),
        ("bug", 500, "Internal server error"),
        ("http", 409, "Already exists"),
    ],
)
def test_errors_map_to_consistent_responses(
    client: TestClient, kind: str, status: int, detail: str
) -> None:
    response = client.get(f"/raise/{kind}")

    assert response.status_code == status
    assert response.json() == {"detail": detail}
    assert "X-Request-Id" in response.headers


def test_extra_headers_survive_the_mapping(client: TestClient) -> None:
    assert client.get("/raise/authentication").headers["WWW-Authenticate"] == "Bearer"
    assert client.get("/raise/upstream-429").headers["Retry-After"] == "12"


def test_internals_never_reach_the_caller_or_the_upstream_query_the_logs(
    client: TestClient,
) -> None:
    with capture_logs() as logs:
        bug = client.get("/raise/bug")
        upstream = client.get("/raise/upstream-500")

    assert "secret internal detail" not in bug.text
    assert "api_key" not in upstream.text
    assert "secret" not in repr(
        [log for log in logs if log["event"] == "Upstream call failed"]
    )
