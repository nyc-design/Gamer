import re

import pytest
from fastapi.testclient import TestClient
from starlette.routing import Match

from app.main import ROUTERS, app

# Every endpoint of the capability note: method, path, route function and whether it takes a JSON body.
ENDPOINTS = [
    ("GET", "/games", "list_games", False),
    ("GET", "/games/{game_id}", "get_game", False),
    ("POST", "/sources", "create_source", True),
    ("GET", "/sources", "list_sources", False),
    ("GET", "/sources/entries", "list_source_entries", False),
    ("PATCH", "/sources/entries/{entry_id}", "update_source_entry", True),
    ("PATCH", "/sources/{source_id}", "update_source", True),
    ("POST", "/sources/{source_id}/refresh", "refresh_source", False),
    ("DELETE", "/sources/{source_id}", "delete_source", False),
    ("POST", "/library", "create_library_item", True),
    ("GET", "/library", "list_library_items", False),
    ("GET", "/library/files", "list_library_files", False),
    ("GET", "/library/{item_id}", "get_library_item", False),
    ("PATCH", "/library/{item_id}", "update_library_item", True),
    ("DELETE", "/library/{item_id}", "delete_library_item", False),
    ("POST", "/library/releases", "create_library_release", True),
    ("PATCH", "/library/releases/{release_id}", "update_library_release", True),
    ("DELETE", "/library/releases/{release_id}", "delete_library_release", False),
    ("POST", "/library/dlc", "create_library_dlc", True),
    ("PATCH", "/library/dlc/{dlc_id}", "update_library_dlc", True),
    ("DELETE", "/library/dlc/{dlc_id}", "delete_library_dlc", False),
    ("GET", "/library/files/{file_id}/resolve", "resolve_library_file", False),
    ("GET", "/assets", "list_assets", False),
    ("POST", "/assets", "create_asset", True),
    ("DELETE", "/assets/{asset_id}", "delete_asset", False),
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
