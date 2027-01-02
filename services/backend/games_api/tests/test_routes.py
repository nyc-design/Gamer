import re

import pytest
from fastapi.testclient import TestClient
from starlette.routing import Match

from app.main import ROUTERS, app

# Every endpoint of the capability note: method, path and route function.
ENDPOINTS = [
    ("GET", "/games", "list_games"),
    ("GET", "/games/{game_id}", "get_game"),
    ("POST", "/sources", "create_source"),
    ("GET", "/sources", "list_sources"),
    ("GET", "/sources/entries", "list_source_entries"),
    ("PATCH", "/sources/entries/{entry_id}", "update_source_entry"),
    ("PATCH", "/sources/{source_id}", "update_source"),
    ("POST", "/sources/{source_id}/refresh", "refresh_source"),
    ("DELETE", "/sources/{source_id}", "delete_source"),
    ("POST", "/library", "create_library_item"),
    ("GET", "/library", "list_library_items"),
    ("GET", "/library/files", "list_library_files"),
    ("GET", "/library/{item_id}", "get_library_item"),
    ("PATCH", "/library/{item_id}", "update_library_item"),
    ("DELETE", "/library/{item_id}", "delete_library_item"),
    ("POST", "/library/releases", "create_library_release"),
    ("PATCH", "/library/releases/{release_id}", "update_library_release"),
    ("DELETE", "/library/releases/{release_id}", "delete_library_release"),
    ("POST", "/library/dlc", "create_library_dlc"),
    ("PATCH", "/library/dlc/{dlc_id}", "update_library_dlc"),
    ("DELETE", "/library/dlc/{dlc_id}", "delete_library_dlc"),
    ("GET", "/library/files/{file_id}/resolve", "resolve_library_file"),
    ("GET", "/assets", "list_assets"),
    ("POST", "/assets", "create_asset"),
    ("DELETE", "/assets/{asset_id}", "delete_asset"),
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
