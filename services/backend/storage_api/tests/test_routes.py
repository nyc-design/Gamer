import re

import pytest
from fastapi.testclient import TestClient
from starlette.routing import Match

from app.main import ROUTERS, app

# Every endpoint of the capability note: method, path and route function.
ENDPOINTS = [
    ("POST", "/files", "create_file"),
    ("PUT", "/files/{file_id}/content", "set_file_content"),
    ("GET", "/files/{file_id}", "get_file"),
    ("GET", "/files/{file_id}/resolve", "resolve_file"),
    ("PATCH", "/files/{file_id}", "update_file"),
    ("DELETE", "/files/{file_id}", "delete_file"),
    ("GET", "/torrents/{info_hash}", "get_torrent"),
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
