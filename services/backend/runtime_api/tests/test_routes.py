"""The OpenAPI schema holds exactly the designed routes, and none of them is implemented yet."""

from typing import get_args

import pytest
from fastapi.testclient import TestClient
from gamer_shared.contracts.runtime_contracts import (
    ChangeSessionConfigurationsRequest,
    CommandKind,
)

from app.main import app
from app.models.contracts.command_contracts import HOST_KINDS

DESIGNED_ROUTES = [
    ("POST", "/api/runtimes/{runtime_id}/commands/claim"),
    ("POST", "/api/runtimes/{runtime_id}/commands/{command_id}/markers"),
    ("POST", "/api/runtimes/{runtime_id}/commands/{command_id}/finished"),
    ("GET", "/api/sessions/runtimes"),
    ("POST", "/api/sessions"),
    ("GET", "/api/sessions"),
    ("GET", "/api/sessions/{session_id}"),
    ("POST", "/api/sessions/{session_id}/stop"),
    ("PATCH", "/api/sessions/{session_id}/configurations"),
    ("POST", "/api/sessions/{session_id}/actions"),
    ("GET", "/api/sessions/{session_id}/actions"),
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
    "/api/sessions/{session_id}/configurations": {"appearance_configuration_id": None},
    "/api/sessions/{session_id}/actions": {
        "tool_id": "recorder",
        "action": "save_replay",
        "parameters": {"seconds": 30},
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
        json=VALID_BODIES.get(path) if method != "GET" else None,
    )

    assert response.status_code == 501


def test_the_session_route_needs_the_acting_user() -> None:
    assert TestClient(app).get("/api/sessions").status_code == 422


def test_the_kinds_that_run_on_the_host_are_command_kinds() -> None:
    assert HOST_KINDS <= set(get_args(CommandKind))


def test_a_configuration_change_tells_left_out_from_turned_off() -> None:
    change = ChangeSessionConfigurationsRequest(appearance_configuration_id=None)

    assert change.model_fields_set == {"appearance_configuration_id"}
