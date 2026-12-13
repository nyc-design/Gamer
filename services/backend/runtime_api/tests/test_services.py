"""The functions that the `start_session` outline names exist where the outline's reader will look for them. None is implemented yet."""

import inspect
from importlib import import_module

import pytest

from app.api.session_route import start_session

START_SESSION_FUNCTIONS = [
    ("app.services.runtimes.runtime_status", "is_runtime_online"),
    ("app.services.clients.library_client", "get_games"),
    ("app.services.emulators.emulator_support", "find_platform_support"),
    ("app.services.clients.saves_client", "get_save_slot"),
    ("app.services.shared.release_lookup", "find_release"),
    ("app.services.shared.release_lookup", "find_package"),
    ("app.services.emulators.emulator_support", "find_missing_firmware"),
    ("app.services.tools.tool_selection", "check_tool_selection"),
    (
        "app.services.configurations.session_configurations",
        "fill_configuration_defaults",
    ),
    (
        "app.services.configurations.session_configurations",
        "check_session_configuration",
    ),
    ("app.services.clients.saves_client", "check_out_save_slot"),
    ("app.services.sessions.session_commands", "store_new_session"),
    ("app.services.clients.saves_client", "release_save_checkout"),
    ("app.services.sessions.session_commands", "queue_start_commands"),
    ("app.services.runtimes.runtime_nudge", "publish_nudge"),
    ("app.services.sessions.session_details", "build_session_details"),
]


@pytest.mark.parametrize(("module_name", "function_name"), START_SESSION_FUNCTIONS)
def test_a_function_that_start_session_names_exists_and_is_documented(
    module_name: str, function_name: str
) -> None:
    function = getattr(import_module(module_name), function_name)

    assert callable(function)
    assert function.__doc__
    assert f"`{function_name}`" in inspect.getsource(start_session)
