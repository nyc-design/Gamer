import re

import pytest
from fastapi.testclient import TestClient
from starlette.routing import Match

from app.main import ROUTERS, app

# Every endpoint of the capability note: method, path, route function and whether it takes a JSON body.
ENDPOINTS = [
    ("GET", "/auth/session", "get_auth_session", False),
    ("GET", "/auth/login", "start_auth_login", False),
    ("GET", "/auth/callback", "complete_auth_login", False),
    ("POST", "/auth/logout", "logout", False),
    ("GET", "/library", "get_library", False),
    ("DELETE", "/library/{game_id}", "delete_library_game", False),
    ("GET", "/search", "search_games", False),
    ("GET", "/sources", "list_sources", False),
    ("POST", "/sources", "create_source", True),
    ("PATCH", "/sources/{source_id}", "update_source", True),
    ("POST", "/sources/{source_id}/refresh", "refresh_source", False),
    ("PUT", "/sources/{source_id}/enabled", "set_source_enabled", True),
    ("DELETE", "/sources/{source_id}", "delete_source", False),
    ("GET", "/source-entries", "list_source_entries", False),
    ("GET", "/source-entries/game-options", "list_source_entry_game_options", False),
    ("PUT", "/source-entries/{entry_id}/match", "set_source_entry_match", True),
    ("GET", "/games/{game_id}", "get_game", False),
    ("GET", "/games/{game_id}/additions", "get_game_additions", False),
    ("PUT", "/games/{game_id}/preferred-release", "set_game_preferred_release", True),
    ("POST", "/games/releases", "create_game_release", True),
    (
        "PUT",
        "/games/releases/{release_id}/identification",
        "set_game_release_identification",
        True,
    ),
    (
        "PUT",
        "/games/releases/{release_id}/executable-path",
        "set_game_release_executable_path",
        True,
    ),
    ("POST", "/games/releases/{release_id}/move", "move_game_release", True),
    (
        "POST",
        "/games/releases/{release_id}/dismiss-warnings",
        "dismiss_game_release_warnings",
        False,
    ),
    ("DELETE", "/games/releases/{release_id}", "delete_game_release", False),
    ("POST", "/games/dlc", "create_game_dlc", True),
    ("PUT", "/games/dlc/{dlc_id}/identification", "set_game_dlc_identification", True),
    ("POST", "/games/dlc/{dlc_id}/move", "move_game_dlc", True),
    (
        "POST",
        "/games/dlc/{dlc_id}/dismiss-warnings",
        "dismiss_game_dlc_warnings",
        False,
    ),
    ("DELETE", "/games/dlc/{dlc_id}", "delete_game_dlc", False),
    ("POST", "/games/assets", "create_game_asset", True),
    ("DELETE", "/games/assets/{asset_id}", "delete_game_asset", False),
    ("GET", "/games/files/{file_id}/resolve", "resolve_game_file", False),
    ("GET", "/games/captures/{capture_id}/resolve", "resolve_game_capture", False),
    ("PATCH", "/games/captures/{capture_id}", "update_game_capture", True),
    ("DELETE", "/games/captures/{capture_id}", "delete_game_capture", False),
    ("POST", "/games/save-slots", "create_game_save_slot", True),
    ("GET", "/save-slots/{slot_id}", "get_save_slot", False),
    ("PUT", "/save-slots/{slot_id}/name", "set_save_slot_name", True),
    ("PUT", "/save-slots/{slot_id}/branch", "set_save_slot_branch", True),
    ("DELETE", "/save-slots/branches/{branch_id}", "delete_save_slot_branch", False),
    ("POST", "/save-slots/{slot_id}/saves", "create_save_slot_save", True),
    (
        "PUT",
        "/save-slots/versions/{version_id}/keep",
        "set_save_slot_version_keep",
        True,
    ),
    (
        "POST",
        "/save-slots/versions/{version_id}/restore",
        "restore_save_slot_version",
        True,
    ),
    (
        "GET",
        "/save-slots/versions/{version_id}/export",
        "export_save_slot_version",
        False,
    ),
    ("POST", "/save-slots/branches/{branch_id}/copy", "copy_save_slot_branch", True),
    ("DELETE", "/save-slots/{slot_id}", "delete_save_slot", False),
    ("GET", "/hotkey-profiles", "list_hotkey_profiles", False),
    ("GET", "/hotkey-actions", "list_hotkey_actions", False),
    ("POST", "/hotkey-profiles", "create_hotkey_profile", True),
    ("GET", "/hotkey-profiles/{profile_id}", "get_hotkey_profile", False),
    ("PATCH", "/hotkey-profiles/{profile_id}", "update_hotkey_profile", True),
    ("DELETE", "/hotkey-profiles/{profile_id}", "delete_hotkey_profile", False),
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
    (
        "PUT",
        "/hotkey-profiles/{profile_id}/default",
        "set_hotkey_profile_default",
        True,
    ),
    ("GET", "/shaders", "list_shaders", False),
    ("POST", "/shaders/presets", "create_shader_preset", True),
    ("GET", "/shaders/presets/{preset_id}", "get_shader_preset", False),
    ("PATCH", "/shaders/presets/{preset_id}", "update_shader_preset", True),
    ("DELETE", "/shaders/presets/{preset_id}", "delete_shader_preset", False),
    ("GET", "/shaders/{shader_id}", "get_shader", False),
    ("GET", "/controller-mappings", "list_controller_mappings", False),
    ("POST", "/controller-mappings", "create_controller_mapping", True),
    (
        "GET",
        "/controller-mappings/emulators",
        "list_controller_mapping_emulators",
        False,
    ),
    (
        "GET",
        "/controller-mappings/emulators/{emulator_id}/controls",
        "list_controller_mapping_emulator_controls",
        False,
    ),
    ("GET", "/controller-mappings/{mapping_id}", "get_controller_mapping", False),
    ("PATCH", "/controller-mappings/{mapping_id}", "update_controller_mapping", True),
    ("DELETE", "/controller-mappings/{mapping_id}", "delete_controller_mapping", False),
    ("GET", "/sessions", "list_sessions", False),
    ("GET", "/arcades", "list_arcades", False),
    ("POST", "/arcades/enrollment-codes", "create_arcade_enrollment_code", True),
    ("DELETE", "/arcades/{arcade_id}", "delete_arcade", False),
    ("GET", "/session-builder", "get_session_builder", False),
    ("GET", "/session-builder/games", "list_session_builder_games", False),
    ("GET", "/session-builder/choices", "get_session_builder_choices", False),
    ("POST", "/session-builder/start", "start_session", True),
    ("GET", "/sessions/{session_id}", "get_session", False),
    ("GET", "/sessions/{session_id}/choices", "get_session_choices", False),
    ("GET", "/sessions/{session_id}/games", "list_session_games", False),
    ("PATCH", "/sessions/{session_id}", "update_session", True),
    ("POST", "/sessions/{session_id}/actions", "create_session_action", True),
    ("POST", "/sessions/{session_id}/stop", "stop_session", False),
    ("GET", "/emulators", "list_emulators", False),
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
    ("POST", "/emulators/firmware", "create_emulator_firmware", True),
    ("DELETE", "/emulators/firmware/{firmware_id}", "delete_emulator_firmware", False),
    (
        "GET",
        "/emulators/{emulator_id}/configuration-settings",
        "list_emulator_configuration_settings",
        False,
    ),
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
    ("GET", "/settings", "get_settings", False),
    ("PATCH", "/settings", "update_settings", True),
    (
        "POST",
        "/settings/providers/{provider_id}/login",
        "start_settings_provider_login",
        True,
    ),
    (
        "GET",
        "/settings/providers/{provider_id}/login",
        "get_settings_provider_login",
        False,
    ),
    (
        "POST",
        "/settings/providers/{provider_id}/login/complete",
        "complete_settings_provider_login",
        True,
    ),
    (
        "POST",
        "/settings/providers/{provider_id}/logout",
        "logout_settings_provider",
        False,
    ),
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
