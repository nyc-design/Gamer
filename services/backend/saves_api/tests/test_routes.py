import re

import pytest
from fastapi.testclient import TestClient
from starlette.routing import Match

from app.main import ROUTERS, app

# Every endpoint of the capability note: method, path, route function and whether it takes a JSON body.
ENDPOINTS = [
    ("GET", "/slots", "list_slots", False),
    ("POST", "/slots", "create_slot", True),
    ("GET", "/slots/{slot_id}", "get_slot", False),
    ("PATCH", "/slots/{slot_id}", "update_slot", True),
    ("DELETE", "/slots/{slot_id}", "delete_slot", False),
    ("POST", "/slots/{slot_id}/saves", "create_slot_save", True),
    ("POST", "/checkouts", "create_checkout", True),
    ("PATCH", "/checkouts/{lease_id}", "update_checkout", True),
    ("DELETE", "/checkouts/{lease_id}", "delete_checkout", False),
    ("POST", "/branches", "create_branch", True),
    ("DELETE", "/branches/{branch_id}", "delete_branch", False),
    ("GET", "/versions", "list_versions", False),
    ("GET", "/versions/files/{file_id}/resolve", "resolve_version_file", False),
    ("PATCH", "/versions/{version_id}", "update_version", True),
    ("GET", "/versions/{version_id}/export", "export_version", False),
    ("GET", "/captures", "list_captures", False),
    ("POST", "/captures", "create_capture", True),
    ("GET", "/captures/{capture_id}/resolve", "resolve_capture", False),
    ("PATCH", "/captures/{capture_id}", "update_capture", True),
    ("DELETE", "/captures/{capture_id}", "delete_capture", False),
]

# The app's routes in the order a request is matched against them.
ROUTES = [route for router in ROUTERS for route in router.routes]


def test_health_check_is_available_but_not_in_the_client_schema():
    with TestClient(app) as client:
        response = client.get("/healthz")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
        assert "/healthz" not in client.get("/openapi.json").json()["paths"]


@pytest.mark.parametrize(("method", "path", "function", "has_body"), ENDPOINTS)
def test_endpoint_is_registered_and_answers_501(method, path, function, has_body):
    url = "/api" + re.sub(r"\{[^}]+\}", "x", path)
    scope = {"type": "http", "method": method, "path": url, "root_path": ""}
    matched = next(route for route in ROUTES if route.matches(scope)[0] == Match.FULL)
    # A static path declared after a path with an identifier would be answered by the wrong function.
    assert matched.name == function

    with TestClient(app) as client:
        response = client.request(method, url, json={} if has_body else None)
        assert response.status_code == 501


def test_the_app_has_no_endpoint_outside_the_capability_note():
    declared = {(method, route.path) for route in ROUTES for method in route.methods}
    listed = {
        (method, "/api" + path.replace("{path}", "{path:path}"))
        for method, path, _, _ in ENDPOINTS
    }
    assert declared == listed
