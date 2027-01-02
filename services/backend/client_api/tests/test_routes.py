import re

import pytest
from fastapi.testclient import TestClient
from starlette.routing import Match

from app.main import ROUTERS, app

# Every endpoint of the capability note: method, path and route function.
ENDPOINTS = [
    ("GET", "/auth/session", "get_auth_session"),
    ("GET", "/auth/login", "start_auth_login"),
    ("GET", "/auth/callback", "complete_auth_login"),
    ("POST", "/auth/logout", "logout"),
    ("GET", "/library", "get_library"),
    ("DELETE", "/library/{game_id}", "delete_library_game"),
    ("GET", "/search", "search_games"),
    ("GET", "/sources", "list_sources"),
    ("POST", "/sources", "create_source"),
    ("PATCH", "/sources/{source_id}", "update_source"),
    ("POST", "/sources/{source_id}/refresh", "refresh_source"),
    ("PUT", "/sources/{source_id}/enabled", "set_source_enabled"),
    ("DELETE", "/sources/{source_id}", "delete_source"),
    ("GET", "/source-entries", "list_source_entries"),
    ("GET", "/source-entries/game-options", "list_source_entry_game_options"),
    ("PUT", "/source-entries/{entry_id}/match", "set_source_entry_match"),
    ("GET", "/games/{game_id}", "get_game"),
    ("GET", "/games/{game_id}/additions", "get_game_additions"),
    ("PUT", "/games/{game_id}/preferred-release", "set_game_preferred_release"),
    ("POST", "/games/releases", "create_game_release"),
    (
        "PUT",
        "/games/releases/{release_id}/identification",
        "set_game_release_identification",
    ),
    (
        "PUT",
        "/games/releases/{release_id}/executable-path",
        "set_game_release_executable_path",
    ),
    ("POST", "/games/releases/{release_id}/move", "move_game_release"),
    (
        "POST",
        "/games/releases/{release_id}/dismiss-warnings",
        "dismiss_game_release_warnings",
    ),
    ("DELETE", "/games/releases/{release_id}", "delete_game_release"),
    ("POST", "/games/dlc", "create_game_dlc"),
    ("PUT", "/games/dlc/{dlc_id}/identification", "set_game_dlc_identification"),
    ("POST", "/games/dlc/{dlc_id}/move", "move_game_dlc"),
    (
        "POST",
        "/games/dlc/{dlc_id}/dismiss-warnings",
        "dismiss_game_dlc_warnings",
    ),
    ("DELETE", "/games/dlc/{dlc_id}", "delete_game_dlc"),
    ("POST", "/games/assets", "create_game_asset"),
    ("DELETE", "/games/assets/{asset_id}", "delete_game_asset"),
    ("GET", "/games/files/{file_id}/resolve", "resolve_game_file"),
    ("GET", "/games/captures/{capture_id}/resolve", "resolve_game_capture"),
    ("PATCH", "/games/captures/{capture_id}", "update_game_capture"),
    ("DELETE", "/games/captures/{capture_id}", "delete_game_capture"),
    ("POST", "/games/save-slots", "create_game_save_slot"),
    ("GET", "/save-slots/{slot_id}", "get_save_slot"),
    ("PUT", "/save-slots/{slot_id}/name", "set_save_slot_name"),
    ("PUT", "/save-slots/{slot_id}/branch", "set_save_slot_branch"),
    ("DELETE", "/save-slots/branches/{branch_id}", "delete_save_slot_branch"),
    ("POST", "/save-slots/{slot_id}/saves", "create_save_slot_save"),
    (
        "PUT",
        "/save-slots/versions/{version_id}/keep",
        "set_save_slot_version_keep",
    ),
    (
        "POST",
        "/save-slots/versions/{version_id}/restore",
        "restore_save_slot_version",
    ),
    (
        "GET",
        "/save-slots/versions/{version_id}/export",
        "export_save_slot_version",
    ),
    ("POST", "/save-slots/branches/{branch_id}/copy", "copy_save_slot_branch"),
    ("DELETE", "/save-slots/{slot_id}", "delete_save_slot"),
    ("GET", "/hotkey-profiles", "list_hotkey_profiles"),
    ("GET", "/hotkey-actions", "list_hotkey_actions"),
    ("POST", "/hotkey-profiles", "create_hotkey_profile"),
    ("GET", "/hotkey-profiles/{profile_id}", "get_hotkey_profile"),
    ("PATCH", "/hotkey-profiles/{profile_id}", "update_hotkey_profile"),
    ("DELETE", "/hotkey-profiles/{profile_id}", "delete_hotkey_profile"),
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
    (
        "PUT",
        "/hotkey-profiles/{profile_id}/default",
        "set_hotkey_profile_default",
    ),
    ("GET", "/shaders", "list_shaders"),
    ("POST", "/shaders/presets", "create_shader_preset"),
    ("GET", "/shaders/presets/{preset_id}", "get_shader_preset"),
    ("PATCH", "/shaders/presets/{preset_id}", "update_shader_preset"),
    ("DELETE", "/shaders/presets/{preset_id}", "delete_shader_preset"),
    ("GET", "/shaders/{shader_id}", "get_shader"),
    ("GET", "/controller-mappings", "list_controller_mappings"),
    ("POST", "/controller-mappings", "create_controller_mapping"),
    (
        "GET",
        "/controller-mappings/emulators",
        "list_controller_mapping_emulators",
    ),
    (
        "GET",
        "/controller-mappings/emulators/{emulator_id}/controls",
        "list_controller_mapping_emulator_controls",
    ),
    ("GET", "/controller-mappings/{mapping_id}", "get_controller_mapping"),
    ("PATCH", "/controller-mappings/{mapping_id}", "update_controller_mapping"),
    ("DELETE", "/controller-mappings/{mapping_id}", "delete_controller_mapping"),
    ("GET", "/sessions", "list_sessions"),
    ("GET", "/arcades", "list_arcades"),
    ("POST", "/arcades/enrollment-codes", "create_arcade_enrollment_code"),
    ("DELETE", "/arcades/{arcade_id}", "delete_arcade"),
    ("GET", "/session-builder", "get_session_builder"),
    ("GET", "/session-builder/games", "list_session_builder_games"),
    ("GET", "/session-builder/choices", "get_session_builder_choices"),
    ("POST", "/session-builder/start", "start_session"),
    ("GET", "/sessions/{session_id}", "get_session"),
    ("GET", "/sessions/{session_id}/choices", "get_session_choices"),
    ("GET", "/sessions/{session_id}/games", "list_session_games"),
    ("PATCH", "/sessions/{session_id}", "update_session"),
    ("POST", "/sessions/{session_id}/actions", "create_session_action"),
    ("POST", "/sessions/{session_id}/stop", "stop_session"),
    ("GET", "/emulators", "list_emulators"),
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
    ("POST", "/emulators/firmware", "create_emulator_firmware"),
    ("DELETE", "/emulators/firmware/{firmware_id}", "delete_emulator_firmware"),
    (
        "GET",
        "/emulators/{emulator_id}/configuration-settings",
        "list_emulator_configuration_settings",
    ),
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
    ("GET", "/settings", "get_settings"),
    ("PATCH", "/settings", "update_settings"),
    (
        "POST",
        "/settings/providers/{provider_id}/login",
        "start_settings_provider_login",
    ),
    (
        "GET",
        "/settings/providers/{provider_id}/login",
        "get_settings_provider_login",
    ),
    (
        "POST",
        "/settings/providers/{provider_id}/login/complete",
        "complete_settings_provider_login",
    ),
    (
        "POST",
        "/settings/providers/{provider_id}/logout",
        "logout_settings_provider",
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
