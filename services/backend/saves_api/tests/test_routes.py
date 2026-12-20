import inspect

import pytest
from fastapi.testclient import TestClient
from gamer_shared.clients.saves_client import SavesClient
from gamer_shared.contracts.saves_contracts import SIGIL_MEDIA_TYPE
from gamer_shared.core.services import Service
from gamer_shared.dependencies.auth.permissions import SERVICE_GRANTS, Permission
from gamer_shared.pagination import MAX_LIMIT

from app.main import app


def test_health_check_is_available_but_not_in_the_client_schema():
    with TestClient(app) as client:
        response = client.get("/healthz")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
        assert "/healthz" not in client.get("/openapi.json").json()["paths"]


NEW_SLOT = "/saves/slots?game_id=game&name=First&kind=save"
CAPTURE = {
    "slot_id": "slot",
    "session_id": "session",
    "kind": "screenshot",
    "file_name": "photo.png",
    "storage_file_id": "file",
    "size_bytes": 512,
}
AUTH = {"Authorization": "Bearer test-token"}
HEADERS = {**AUTH, "X-User-Id": "user"}
# A request whose body is a Sigil binary.
SIGIL = {"content": b"sigil", "headers": {"Content-Type": SIGIL_MEDIA_TYPE}}


@pytest.mark.parametrize(
    "method,path,operation,request_arguments",
    [
        ("POST", NEW_SLOT, "create_save_slot", SIGIL),
        ("GET", "/saves/slots?game_id=game", "list_save_slots", {}),
        ("GET", "/saves/slots/slot", "get_save_slot", {}),
        (
            "PATCH",
            "/saves/slots/slot",
            "update_save_slot",
            {"json": {"name": "Second"}},
        ),
        ("DELETE", "/saves/slots/slot", "delete_save_slot", {}),
        (
            "POST",
            "/saves/slots/slot/checkout",
            "check_out_save_slot",
            {"json": {"session_id": "session"}},
        ),
        (
            "POST",
            "/saves/slots/slot/versions?lease_id=lease&promote=false",
            "add_save_version",
            SIGIL,
        ),
        ("DELETE", "/saves/slots/slot/checkout/lease", "release_save_slot", {}),
        ("GET", "/saves/versions?save_slot_id=slot", "list_save_versions", {}),
        ("GET", "/saves/versions/version", "get_save_version", {}),
        (
            "PUT",
            "/saves/versions/version/pin",
            "toggle_save_version_pin",
            {"json": {"is_pinned": True}},
        ),
        (
            "GET",
            "/saves/export?version_id=version",
            "export_save_version",
            {},
        ),
        ("GET", "/captures", "list_captures", {}),
        ("POST", "/captures", "create_capture", {"json": CAPTURE}),
        ("GET", "/captures/photo", "get_capture", {}),
        (
            "PATCH",
            "/captures/photo",
            "update_capture",
            {"json": {"file_name": "renamed.png"}},
        ),
        ("DELETE", "/captures/photo", "delete_capture", {}),
        ("GET", "/captures/photo/download", "download_capture", {}),
    ],
)
def test_stub_and_client(method, path, operation, request_arguments, monkeypatch):
    required = Permission.SAVES_READ if method == "GET" else Permission.SAVES_WRITE
    arguments = request_arguments | {
        "headers": HEADERS | request_arguments.get("headers", {})
    }
    with TestClient(app) as client:
        monkeypatch.setitem(SERVICE_GRANTS, Service.CLIENT_API, frozenset())
        denied = client.request(method, f"/api{path}", **arguments)
        assert denied.status_code == 403
        monkeypatch.setitem(SERVICE_GRANTS, Service.CLIENT_API, frozenset({required}))
        response = client.request(method, f"/api{path}", **arguments)
        assert response.status_code == 501
        assert response.json() == {"detail": "Not implemented"}
        assert hasattr(SavesClient, operation)
        schema_path = next(
            key
            for key, methods in app.openapi()["paths"].items()
            if methods.get(method.lower(), {}).get("operationId") == operation
        )
        assert (
            schema_path.format(
                save_slot_id="slot",
                version_id="version",
                lease_id="lease",
                capture_id="photo",
            )
            == f"/api{path}".partition("?")[0]
        )


def test_service_token_and_acting_user_are_both_required(verifier):
    slots = "/api/saves/slots?game_id=game"
    with TestClient(app) as client:
        assert client.get(slots, headers={"X-User-Id": "user"}).status_code == 401
        assert client.get(f"{slots}&user_id=user", headers=AUTH).status_code == 400
        assert client.get(slots, headers={**AUTH, "X-User-Id": " "}).status_code == 400
        verifier.return_value = {"sub": "unknown"}
        assert client.get(slots, headers=HEADERS).status_code == 401


@pytest.mark.parametrize(
    "path",
    ["saves/slots?game_id=game", "saves/versions?save_slot_id=slot", "captures?"],
)
def test_shared_pagination(path):
    with TestClient(app, headers=HEADERS) as client:
        assert client.get(f"/api/{path}&limit={MAX_LIMIT}").status_code == 501
        assert client.get(f"/api/{path}&limit={MAX_LIMIT + 1}").status_code == 422
        assert client.get(f"/api/{path}&offset=-1").status_code == 422


@pytest.mark.parametrize(
    "method,path,body",
    [
        # A slot belongs to one game, so both routes need the game.
        ("GET", "/saves/slots", None),
        ("POST", "/saves/slots?name=First&kind=save", None),
        # A state loads only in the emulator that wrote it.
        ("POST", "/saves/slots?game_id=game&name=First&kind=state", None),
        ("GET", "/saves/slots?game_id=game&user_id=other", None),
        # A version request names exactly one of its selectors.
        ("GET", "/saves/versions", None),
        ("GET", "/saves/versions?save_slot_id=slot&game_id=game", None),
        ("GET", "/saves/export", None),
        ("GET", "/saves/export?version_id=version&save_slot_id=slot", None),
        ("GET", "/saves/export?version_id=", None),
        ("POST", "/saves/slots/slot/versions", None),
        ("POST", "/saves/slots/slot/checkout", {"arcade_id": "arcade"}),
        ("PUT", "/saves/versions/version/pin", {"is_pinned": "yes"}),
        ("GET", "/captures?limit=0", None),
        ("POST", "/captures", {**CAPTURE, "kind": "save"}),
    ],
)
def test_validation_precedes_stub(method, path, body):
    with TestClient(app, headers=HEADERS) as client:
        assert client.request(method, f"/api{path}", json=body).status_code == 422


def test_client_sends_and_yields_sigil_binaries():
    arguments = inspect.signature(SavesClient.add_save_version).parameters
    assert "content" in arguments and "lease_id" in arguments
    assert "content" in inspect.signature(SavesClient.create_save_slot).parameters
    # A method that answers with a Sigil binary yields the unread response, so the caller can read the lease headers.
    for operation in (SavesClient.check_out_save_slot, SavesClient.export_save_version):
        assert inspect.isasyncgenfunction(inspect.unwrap(operation))
