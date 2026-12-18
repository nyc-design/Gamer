import pytest
from fastapi.testclient import TestClient
from gamer_shared.clients.saves_client import SavesClient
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


BASE = {"session_id": "session", "base_version_id": "initial", "base_hash": None}
SLOT = {"name": "First", "kind": "save", "target": {"scope": "game", "game_id": "game"}}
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


@pytest.mark.parametrize(
    "method,path,operation,body",
    [
        ("GET", "/saves", "list_save_slots", None),
        ("POST", "/saves", "create_save_slot", SLOT),
        ("GET", "/saves/slot", "get_save_slot", None),
        ("PATCH", "/saves/slot", "update_save_slot", {"name": "Second"}),
        ("DELETE", "/saves/slot", "delete_save_slot", None),
        ("GET", "/saves/slot/versions", "list_save_versions", None),
        ("GET", "/saves/slot/versions/version", "get_save_version", None),
        ("POST", "/saves/slot/versions/version/restore", "restore_save_version", None),
        (
            "PATCH",
            "/saves/slot/versions/version",
            "update_save_version",
            {"is_pinned": True},
        ),
        ("DELETE", "/saves/slot/versions/version", "delete_save_version", None),
        ("POST", "/saves/slot/import", "import_save", {"storage_file_id": "file"}),
        ("GET", "/saves/slot/export", "export_save", None),
        (
            "POST",
            "/saves/slot/checkout",
            "check_out_save_slot",
            {"session_id": "session", "arcade_id": "arcade"},
        ),
        ("POST", "/saves/slot/finalize", "finalize_save_slot", BASE),
        ("DELETE", "/saves/slot/checkout/session", "release_save_slot", None),
        (
            "PUT",
            "/saves/slot/working-files",
            "record_working_file",
            {
                **BASE,
                "path": "game.sav",
                "storage_file_id": "file",
                "size_bytes": 10,
                "written_at": "2026-12-17T00:00:00Z",
            },
        ),
        (
            "POST",
            "/saves/slot/from-working-files",
            "create_save_slot_from_working_files",
            {**BASE, "name": "Second", "kind": "state", "paths": ["game.state"]},
        ),
        ("GET", "/captures", "list_captures", None),
        ("POST", "/captures", "create_capture", CAPTURE),
        ("GET", "/captures/photo", "get_capture", None),
        ("PATCH", "/captures/photo", "update_capture", {"file_name": "renamed.png"}),
        ("DELETE", "/captures/photo", "delete_capture", None),
        ("GET", "/captures/photo/download", "download_capture", None),
    ],
)
def test_stub_and_client(method, path, operation, body, monkeypatch):
    required = Permission.SAVES_READ if method == "GET" else Permission.SAVES_WRITE
    with TestClient(app) as client:
        monkeypatch.setitem(SERVICE_GRANTS, Service.CLIENT_API, frozenset())
        denied = client.request(method, f"/api{path}", headers=HEADERS, json=body)
        assert denied.status_code == 403
        monkeypatch.setitem(SERVICE_GRANTS, Service.CLIENT_API, frozenset({required}))
        response = client.request(method, f"/api{path}", headers=HEADERS, json=body)
        assert response.status_code == 501
        assert response.json() == {"detail": "Not implemented"}
        assert callable(getattr(SavesClient, operation))
        schema_path = next(
            key
            for key, methods in app.openapi()["paths"].items()
            if methods.get(method.lower(), {}).get("operationId") == operation
        )
        assert (
            schema_path.format(
                save_slot_id="slot",
                version_id="version",
                session_id="session",
                capture_id="photo",
            )
            == f"/api{path}"
        )


def test_service_token_and_acting_user_are_both_required(verifier):
    with TestClient(app) as client:
        assert (
            client.get("/api/saves", headers={"X-User-Id": "user"}).status_code == 401
        )
        assert client.get("/api/saves?user_id=user", headers=AUTH).status_code == 400
        assert (
            client.get("/api/saves", headers={**AUTH, "X-User-Id": " "}).status_code
            == 400
        )
        verifier.return_value = {"sub": "unknown"}
        assert client.get("/api/saves", headers=HEADERS).status_code == 401


@pytest.mark.parametrize("path", ["saves", "saves/slot/versions", "captures"])
def test_shared_pagination(path):
    with TestClient(app, headers=HEADERS) as client:
        assert client.get(f"/api/{path}?limit={MAX_LIMIT}").status_code == 501
        assert client.get(f"/api/{path}?limit={MAX_LIMIT + 1}").status_code == 422
        assert client.get(f"/api/{path}?offset=-1").status_code == 422


def test_validation_precedes_stub():
    with TestClient(app) as client:
        assert (
            client.get(
                "/api/saves/slot/export?version_id=", headers=HEADERS
            ).status_code
            == 422
        )
        assert (
            client.get("/api/saves?user_id=other", headers=HEADERS).status_code == 422
        )
        assert client.get("/api/captures?limit=0", headers=HEADERS).status_code == 422
        assert (
            client.post(
                "/api/saves",
                headers=HEADERS,
                json={**SLOT, "target": {"scope": "game"}},
            ).status_code
            == 422
        )
        assert (
            client.post(
                "/api/captures", headers=HEADERS, json={**CAPTURE, "kind": "save"}
            ).status_code
            == 422
        )
        assert (
            client.post(
                "/api/saves/slot/finalize",
                headers=HEADERS,
                json={"session_id": "session"},
            ).status_code
            == 422
        )
