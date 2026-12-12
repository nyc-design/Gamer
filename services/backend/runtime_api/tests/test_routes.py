"""The OpenAPI schema holds exactly the designed routes, and none of them is implemented yet."""

import pytest
from fastapi.testclient import TestClient

from app.main import app

DESIGNED_ROUTES = [
    ("POST", "/api/runtimes/{runtime_id}/commands/claim"),
    ("POST", "/api/runtimes/{runtime_id}/commands/{command_id}/markers"),
    ("POST", "/api/runtimes/{runtime_id}/commands/{command_id}/finished"),
    ("GET", "/api/sessions/runtimes"),
    ("POST", "/api/sessions"),
    ("GET", "/api/sessions"),
    ("GET", "/api/sessions/{session_id}"),
    ("POST", "/api/sessions/{session_id}/stop"),
]

VALID_BODIES = {
    "/api/runtimes/{runtime_id}/commands/claim": {"agent_version": "0.1.0"},
    "/api/runtimes/{runtime_id}/commands/{command_id}/markers": {
        "markers": [{"kind": "progress", "data": {"stage": "caching"}}]
    },
    "/api/runtimes/{runtime_id}/commands/{command_id}/finished": {
        "reason": "exited",
        "exit_code": 0,
    },
    "/api/sessions": {
        "runtime_id": "runtime-1",
        "game_ids": ["game-1"],
        "emulator_id": "melonds",
        "save_slot_id": "slot-1",
    },
}


def test_the_schema_holds_every_designed_route() -> None:
    in_schema = {
        (method.upper(), path)
        for path, operations in app.openapi()["paths"].items()
        for method in operations
    }

    assert in_schema == set(DESIGNED_ROUTES)


@pytest.mark.parametrize(("method", "path"), DESIGNED_ROUTES, ids=lambda part: part)
def test_a_valid_call_reaches_the_stub(method: str, path: str) -> None:
    client = TestClient(app)

    response = client.request(
        method,
        path.replace("{", "").replace("}", ""),
        headers={"X-User-Id": "user-1"},
        json=VALID_BODIES.get(path) if method == "POST" else None,
    )

    assert response.status_code == 501


def test_the_session_route_needs_the_acting_user() -> None:
    assert TestClient(app).get("/api/sessions").status_code == 422
