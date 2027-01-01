import re

import pytest
from fastapi.testclient import TestClient
from starlette.routing import Match

from app.main import ROUTERS, app

# Every endpoint of the capability note: method, path, route function and whether it takes a JSON body.
ENDPOINTS = [
    ("GET", "/arcades", "list_arcades", False),
    ("POST", "/arcades/enrollment-codes", "create_arcade_enrollment_code", True),
    ("DELETE", "/arcades/{arcade_id}", "delete_arcade", False),
    ("POST", "/agent/enroll", "enroll_agent", True),
    ("POST", "/agent/commands/claim", "claim_agent_commands", True),
    (
        "POST",
        "/agent/commands/{command_id}/markers",
        "create_agent_command_marker",
        True,
    ),
    ("POST", "/agent/commands/{command_id}/finished", "finish_agent_command", True),
    ("POST", "/sessions", "create_session", True),
    ("GET", "/sessions", "list_sessions", False),
    ("GET", "/sessions/{session_id}", "get_session", False),
    ("POST", "/sessions/{session_id}/stop", "stop_session", False),
    ("PATCH", "/sessions/{session_id}", "update_session", True),
    ("POST", "/sessions/{session_id}/actions", "create_session_action", True),
    ("GET", "/sessions/{session_id}/actions", "list_session_actions", False),
    ("GET", "/emulators", "list_emulators", False),
    ("GET", "/emulators/configurations", "list_emulator_configurations", False),
    ("GET", "/emulators/{emulator_id}", "get_emulator", False),
    ("PATCH", "/emulators/{emulator_id}", "update_emulator", True),
    (
        "PUT",
        "/emulators/platforms/{platform}/default",
        "set_emulator_platform_default",
        True,
    ),
    ("POST", "/emulators/releases", "create_emulator_release", True),
    ("GET", "/emulators/releases/{release_id}", "get_emulator_release", False),
    ("DELETE", "/emulators/releases/{release_id}", "delete_emulator_release", False),
    ("POST", "/emulators/packages", "create_emulator_package", True),
    ("DELETE", "/emulators/packages/{package_id}", "delete_emulator_package", False),
    ("POST", "/emulators/actions", "create_emulator_action", True),
    ("PATCH", "/emulators/actions/{action_id}", "update_emulator_action", True),
    ("DELETE", "/emulators/actions/{action_id}", "delete_emulator_action", False),
    ("POST", "/emulators/configurations", "create_emulator_configuration", True),
    (
        "GET",
        "/emulators/configurations/{configuration_id}",
        "get_emulator_configuration",
        False,
    ),
    (
        "PATCH",
        "/emulators/configurations/{configuration_id}",
        "update_emulator_configuration",
        True,
    ),
    (
        "DELETE",
        "/emulators/configurations/{configuration_id}",
        "delete_emulator_configuration",
        False,
    ),
    ("GET", "/firmware", "list_firmware", False),
    ("POST", "/firmware", "create_firmware", True),
    ("DELETE", "/firmware/{firmware_id}", "delete_firmware", False),
    ("GET", "/tools", "list_tools", False),
    ("POST", "/tools", "create_tool", True),
    ("GET", "/tools/{tool_id}", "get_tool", False),
    ("PATCH", "/tools/{tool_id}", "update_tool", True),
    ("DELETE", "/tools/{tool_id}", "delete_tool", False),
    ("POST", "/tools/releases", "create_tool_release", True),
    ("GET", "/tools/releases/{release_id}", "get_tool_release", False),
    ("PATCH", "/tools/releases/{release_id}", "update_tool_release", True),
    ("DELETE", "/tools/releases/{release_id}", "delete_tool_release", False),
    ("POST", "/tools/packages", "create_tool_package", True),
    ("DELETE", "/tools/packages/{package_id}", "delete_tool_package", False),
    ("POST", "/tools/actions", "create_tool_action", True),
    ("PATCH", "/tools/actions/{action_id}", "update_tool_action", True),
    ("DELETE", "/tools/actions/{action_id}", "delete_tool_action", False),
    ("POST", "/tools/options", "create_tool_option", True),
    ("PATCH", "/tools/options/{option_id}", "update_tool_option", True),
    ("DELETE", "/tools/options/{option_id}", "delete_tool_option", False),
    ("GET", "/controller-mappings", "list_controller_mappings", False),
    ("POST", "/controller-mappings", "create_controller_mapping", True),
    ("GET", "/controller-mappings/controls", "list_controller_mapping_controls", False),
    ("GET", "/controller-mappings/{mapping_id}", "get_controller_mapping", False),
    ("PATCH", "/controller-mappings/{mapping_id}", "update_controller_mapping", True),
    ("DELETE", "/controller-mappings/{mapping_id}", "delete_controller_mapping", False),
    ("GET", "/hotkey-profiles", "list_hotkey_profiles", False),
    ("POST", "/hotkey-profiles", "create_hotkey_profile", True),
    ("GET", "/hotkey-profiles/actions", "list_hotkey_profile_actions", False),
    ("POST", "/hotkey-profiles/bindings", "create_hotkey_profile_binding", True),
    (
        "PATCH",
        "/hotkey-profiles/bindings/{binding_id}",
        "update_hotkey_profile_binding",
        True,
    ),
    (
        "DELETE",
        "/hotkey-profiles/bindings/{binding_id}",
        "delete_hotkey_profile_binding",
        False,
    ),
    ("GET", "/hotkey-profiles/{profile_id}", "get_hotkey_profile", False),
    ("PATCH", "/hotkey-profiles/{profile_id}", "update_hotkey_profile", True),
    ("DELETE", "/hotkey-profiles/{profile_id}", "delete_hotkey_profile", False),
    ("GET", "/shaders", "list_shaders", False),
    ("GET", "/shaders/presets", "list_shader_presets", False),
    ("POST", "/shaders/presets", "create_shader_preset", True),
    ("GET", "/shaders/presets/{preset_id}", "get_shader_preset", False),
    ("PATCH", "/shaders/presets/{preset_id}", "update_shader_preset", True),
    ("DELETE", "/shaders/presets/{preset_id}", "delete_shader_preset", False),
    ("GET", "/shaders/{shader_id}", "get_shader", False),
    ("PROPFIND", "/webdav/{session_id}/{path}", "list_webdav_path", False),
    ("GET", "/webdav/{session_id}/{path}", "read_webdav_file", False),
    ("HEAD", "/webdav/{session_id}/{path}", "stat_webdav_file", False),
    ("PUT", "/webdav/{session_id}/{path}", "write_webdav_file", False),
    ("MOVE", "/webdav/{session_id}/{path}", "move_webdav_path", False),
    ("DELETE", "/webdav/{session_id}/{path}", "delete_webdav_path", False),
    ("MKCOL", "/webdav/{session_id}/{path}", "create_webdav_folder", False),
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
