"""The OpenAPI schema holds exactly the designed routes, and every route that is not implemented yet answers 501."""

from typing import get_args

import pytest
from fastapi.testclient import TestClient
from gamer_shared.contracts.arcade_contracts import (
    ChangeSessionConfigurationsRequest,
    CommandKind,
)

from app.main import app
from app.models.contracts.command_contracts import (
    HOST_KINDS,
    ClaimCommandsResult,
    CommandEnvelope,
    ReportFinishedRequest,
)
from app.models.contracts.procedure_contracts import (
    ApplyParameters,
    ConfigureFile,
    ConfigureParameters,
)

DESIGNED_ROUTES = [
    ("POST", "/api/arcades/enroll"),
    ("POST", "/api/arcades/{arcade_id}/commands/claim"),
    ("POST", "/api/arcades/{arcade_id}/commands/{command_id}/markers"),
    ("POST", "/api/arcades/{arcade_id}/commands/{command_id}/finished"),
    ("GET", "/api/sessions/arcades"),
    ("POST", "/api/sessions/arcades/enrollment-codes"),
    ("DELETE", "/api/sessions/arcades/{arcade_id}"),
    ("POST", "/api/sessions"),
    ("GET", "/api/sessions"),
    ("GET", "/api/sessions/{session_id}"),
    ("POST", "/api/sessions/{session_id}/stop"),
    ("PATCH", "/api/sessions/{session_id}/configurations"),
    ("POST", "/api/sessions/{session_id}/actions"),
    ("GET", "/api/sessions/{session_id}/actions"),
]

VALID_BODIES = {
    "/api/arcades/enroll": {
        "code": "K7M2-9QXD",
        "name": "Living room PC",
        "os": "windows",
        "arch": "x86_64",
        "agent_version": "0.1.0",
    },
    "/api/arcades/{arcade_id}/commands/claim": {"agent_version": "0.1.0"},
    "/api/arcades/{arcade_id}/commands/{command_id}/markers": {
        "markers": [{"sequence": 1, "kind": "progress", "data": {"stage": "caching"}}]
    },
    "/api/arcades/{arcade_id}/commands/{command_id}/finished": {
        "reason": "exited",
        "exit_code": 0,
    },
    "/api/sessions": {
        "arcade_id": "arcade-1",
        "game_ids": ["game-1"],
        "emulator_id": "melonds",
        "save_slot_ids": ["slot-1"],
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


# Implemented routes have their own test files, such as tests/test_start_session.py.
IMPLEMENTED_ROUTES = [("POST", "/api/sessions")]
STUB_ROUTES = [route for route in DESIGNED_ROUTES if route not in IMPLEMENTED_ROUTES]


@pytest.mark.parametrize(("method", "path"), STUB_ROUTES, ids=lambda part: part)
def test_a_valid_call_reaches_the_stub(method: str, path: str) -> None:
    client = TestClient(app)

    response = client.request(
        method,
        path.replace("{", "").replace("}", ""),
        headers={"X-User-Id": "user-1"},
        json=VALID_BODIES.get(path) if method in ("POST", "PATCH") else None,
    )

    assert response.status_code == 501


def test_the_session_route_needs_the_acting_user() -> None:
    assert TestClient(app).get("/api/sessions").status_code == 422


def test_the_kinds_that_run_on_the_host_are_command_kinds() -> None:
    assert HOST_KINDS <= set(get_args(CommandKind))


def test_a_configuration_change_tells_left_out_from_turned_off() -> None:
    change = ChangeSessionConfigurationsRequest(appearance_configuration_id=None)

    assert change.model_fields_set == {"appearance_configuration_id"}


# The claim answer of version 1 of the arcade contract, as Gamer-Arcade's mock backend writes it.
CONTRACT_ENVELOPE = (
    '{"command_id": "c-1", "arcade_id": "a1", "session_id": "s1", "kind": "mount", "runs_on": "environment", '
    '"procedure": "mount@1", "script_sha256": "9f86d081", "parameters": {"webdav_url": "https://example.test"}, '
    '"issued_at": 1797076500, "expires_at": 1797076800}'
)


def test_a_claim_answer_of_the_arcade_contract_is_accepted() -> None:
    result = ClaimCommandsResult.model_validate(
        {
            "commands": [
                {
                    "envelope": CONTRACT_ENVELOPE,
                    "signature": "c2lnbmF0dXJl",
                    "key_id": "test-1",
                    "script": "print()",
                    "secrets": {"webdav_token": "token"},
                }
            ],
            "cancel_command_ids": ["c7"],
        }
    )
    envelope = CommandEnvelope.model_validate_json(result.commands[0].envelope)

    assert envelope.procedure == "mount@1"
    assert envelope.runs_on == "environment"


@pytest.mark.parametrize("command_id", ["has space", "dot.name", "x" * 65, ""])
def test_an_id_that_cannot_be_a_unit_name_is_not_an_envelope(command_id: str) -> None:
    with pytest.raises(ValueError):
        CommandEnvelope.model_validate_json(
            CONTRACT_ENVELOPE.replace('"c-1"', f'"{command_id}"')
        )


def test_a_refused_command_can_be_reported() -> None:
    report = ReportFinishedRequest(
        reason="refused", log_tail="refused: expires_at has passed"
    )

    assert report.exit_code is None


def test_parameters_are_written_the_way_the_procedures_read_them() -> None:
    configure = ConfigureParameters(
        files=[ConfigureFile(source="/configs/a.ini", destination="/users/a.ini")]
    )
    apply = ApplyParameters(replay_seconds=0)

    assert configure.model_dump(by_alias=True, exclude_none=True) == {
        "files": [{"from": "/configs/a.ini", "to": "/users/a.ini"}]
    }
    # A part that is left out stays as it is on the arcade, and 0 is a value.
    assert apply.model_dump(by_alias=True, exclude_none=True) == {"replay_seconds": 0}
