import re

import pytest
from fastapi.testclient import TestClient
from starlette.routing import Match

from app.main import ROUTERS, app

# Every endpoint of the capability note: method, path and route function.
ENDPOINTS = [
    ("GET", "/arcades", "list_arcades"),
    ("POST", "/arcades/enrollment-codes", "create_arcade_enrollment_code"),
    ("DELETE", "/arcades/{arcade_id}", "delete_arcade"),
    ("POST", "/agent/enroll", "enroll_agent"),
    ("POST", "/agent/commands/claim", "claim_agent_commands"),
    (
        "POST",
        "/agent/commands/{command_id}/markers",
        "create_agent_command_marker",
    ),
    ("POST", "/agent/commands/{command_id}/finished", "finish_agent_command"),
    ("POST", "/sessions", "create_session"),
    ("GET", "/sessions", "list_sessions"),
    ("GET", "/sessions/{session_id}", "get_session"),
    ("POST", "/sessions/{session_id}/stop", "stop_session"),
    ("PATCH", "/sessions/{session_id}", "update_session"),
    ("POST", "/sessions/{session_id}/actions", "create_session_action"),
    ("GET", "/sessions/{session_id}/actions", "list_session_actions"),
    ("GET", "/emulators", "list_emulators"),
    ("GET", "/emulators/configurations", "list_emulator_configurations"),
    ("GET", "/emulators/{emulator_id}", "get_emulator"),
    ("PATCH", "/emulators/{emulator_id}", "update_emulator"),
    (
        "PUT",
        "/emulators/platforms/{platform}/default",
        "set_emulator_platform_default",
    ),
    ("POST", "/emulators/releases", "create_emulator_release"),
    ("GET", "/emulators/releases/{release_id}", "get_emulator_release"),
    ("DELETE", "/emulators/releases/{release_id}", "delete_emulator_release"),
    ("POST", "/emulators/packages", "create_emulator_package"),
    ("DELETE", "/emulators/packages/{package_id}", "delete_emulator_package"),
    ("POST", "/emulators/actions", "create_emulator_action"),
    ("PATCH", "/emulators/actions/{action_id}", "update_emulator_action"),
    ("DELETE", "/emulators/actions/{action_id}", "delete_emulator_action"),
    ("POST", "/emulators/configurations", "create_emulator_configuration"),
    (
        "GET",
        "/emulators/configurations/{configuration_id}",
        "get_emulator_configuration",
    ),
    (
        "PATCH",
        "/emulators/configurations/{configuration_id}",
        "update_emulator_configuration",
    ),
    (
        "DELETE",
        "/emulators/configurations/{configuration_id}",
        "delete_emulator_configuration",
    ),
    ("GET", "/firmware", "list_firmware"),
    ("POST", "/firmware", "create_firmware"),
    ("DELETE", "/firmware/{firmware_id}", "delete_firmware"),
    ("GET", "/tools", "list_tools"),
    ("POST", "/tools", "create_tool"),
    ("GET", "/tools/{tool_id}", "get_tool"),
    ("PATCH", "/tools/{tool_id}", "update_tool"),
    ("DELETE", "/tools/{tool_id}", "delete_tool"),
    ("POST", "/tools/releases", "create_tool_release"),
    ("GET", "/tools/releases/{release_id}", "get_tool_release"),
    ("PATCH", "/tools/releases/{release_id}", "update_tool_release"),
    ("DELETE", "/tools/releases/{release_id}", "delete_tool_release"),
    ("POST", "/tools/packages", "create_tool_package"),
    ("DELETE", "/tools/packages/{package_id}", "delete_tool_package"),
    ("POST", "/tools/actions", "create_tool_action"),
    ("PATCH", "/tools/actions/{action_id}", "update_tool_action"),
    ("DELETE", "/tools/actions/{action_id}", "delete_tool_action"),
    ("POST", "/tools/options", "create_tool_option"),
    ("PATCH", "/tools/options/{option_id}", "update_tool_option"),
    ("DELETE", "/tools/options/{option_id}", "delete_tool_option"),
    ("GET", "/controller-mappings", "list_controller_mappings"),
    ("POST", "/controller-mappings", "create_controller_mapping"),
    ("GET", "/controller-mappings/controls", "list_controller_mapping_controls"),
    ("GET", "/controller-mappings/{mapping_id}", "get_controller_mapping"),
    ("PATCH", "/controller-mappings/{mapping_id}", "update_controller_mapping"),
    ("DELETE", "/controller-mappings/{mapping_id}", "delete_controller_mapping"),
    ("GET", "/hotkey-profiles", "list_hotkey_profiles"),
    ("POST", "/hotkey-profiles", "create_hotkey_profile"),
    ("GET", "/hotkey-profiles/actions", "list_hotkey_profile_actions"),
    ("POST", "/hotkey-profiles/bindings", "create_hotkey_profile_binding"),
    (
        "PATCH",
        "/hotkey-profiles/bindings/{binding_id}",
        "update_hotkey_profile_binding",
    ),
    (
        "DELETE",
        "/hotkey-profiles/bindings/{binding_id}",
        "delete_hotkey_profile_binding",
    ),
    ("GET", "/hotkey-profiles/{profile_id}", "get_hotkey_profile"),
    ("PATCH", "/hotkey-profiles/{profile_id}", "update_hotkey_profile"),
    ("DELETE", "/hotkey-profiles/{profile_id}", "delete_hotkey_profile"),
    ("GET", "/shaders", "list_shaders"),
    ("GET", "/shaders/presets", "list_shader_presets"),
    ("POST", "/shaders/presets", "create_shader_preset"),
    ("GET", "/shaders/presets/{preset_id}", "get_shader_preset"),
    ("PATCH", "/shaders/presets/{preset_id}", "update_shader_preset"),
    ("DELETE", "/shaders/presets/{preset_id}", "delete_shader_preset"),
    ("GET", "/shaders/{shader_id}", "get_shader"),
    ("PROPFIND", "/webdav/{session_id}/{path}", "list_webdav_path"),
    ("GET", "/webdav/{session_id}/{path}", "read_webdav_file"),
    ("HEAD", "/webdav/{session_id}/{path}", "stat_webdav_file"),
    ("PUT", "/webdav/{session_id}/{path}", "write_webdav_file"),
    ("MOVE", "/webdav/{session_id}/{path}", "move_webdav_path"),
    ("DELETE", "/webdav/{session_id}/{path}", "delete_webdav_path"),
    ("MKCOL", "/webdav/{session_id}/{path}", "create_webdav_folder"),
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
