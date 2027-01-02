import re

import pytest
from fastapi.testclient import TestClient
from starlette.routing import Match

from app.main import ROUTERS, app

# Every endpoint of the capability note: method, path and route function.
ENDPOINTS = [
    ("GET", "/slots", "list_slots"),
    ("POST", "/slots", "create_slot"),
    ("GET", "/slots/{slot_id}", "get_slot"),
    ("PATCH", "/slots/{slot_id}", "update_slot"),
    ("DELETE", "/slots/{slot_id}", "delete_slot"),
    ("POST", "/slots/{slot_id}/saves", "create_slot_save"),
    ("POST", "/checkouts", "create_checkout"),
    ("PATCH", "/checkouts/{lease_id}", "update_checkout"),
    ("DELETE", "/checkouts/{lease_id}", "delete_checkout"),
    ("POST", "/branches", "create_branch"),
    ("DELETE", "/branches/{branch_id}", "delete_branch"),
    ("GET", "/versions", "list_versions"),
    ("PATCH", "/versions/{version_id}", "update_version"),
    ("GET", "/versions/{version_id}/export", "export_version"),
    ("GET", "/captures", "list_captures"),
    ("POST", "/captures", "create_capture"),
    ("GET", "/captures/{capture_id}/resolve", "resolve_capture"),
    ("PATCH", "/captures/{capture_id}", "update_capture"),
    ("DELETE", "/captures/{capture_id}", "delete_capture"),
]

# The app's routes in the order a request is matched against them.
ROUTES = [route for router in ROUTERS for route in router.routes]


def test_health_check_is_available_but_not_in_the_client_schema():
    with TestClient(app) as client:
        response = client.get("/healthz")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
        assert "/healthz" not in client.get("/openapi.json").json()["paths"]


@pytest.mark.parametrize(("method", "path", "function"), ENDPOINTS)
def test_endpoint_is_registered(method, path, function):
    url = "/api" + re.sub(r"\{[^}]+\}", "x", path)
    scope = {"type": "http", "method": method, "path": url, "root_path": ""}
    matched = next(route for route in ROUTES if route.matches(scope)[0] == Match.FULL)
    # A static path declared after a path with an identifier would be answered by the wrong function.
    assert matched.name == function


def test_the_app_has_no_endpoint_outside_the_capability_note():
    declared = {(method, route.path) for route in ROUTES for method in route.methods}
    listed = {
        (method, "/api" + path.replace("{path}", "{path:path}"))
        for method, path, _ in ENDPOINTS
    }
    assert declared == listed
