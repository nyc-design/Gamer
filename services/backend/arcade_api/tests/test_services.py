"""The functions that the route outlines name exist where the outline's reader will look for them. None is implemented yet."""

import inspect
from importlib import import_module

import pytest

from app.api.arcade_route import claim_commands, report_finished
from app.api.session_route import (
    get_session,
    list_actions,
    list_arcades,
    start_session,
)
from app.services.sessions import command_deadlines
from app.services.sessions.session_commands import queue_start_commands

START_SESSION_FUNCTIONS = [
    ("app.services.arcades.arcade_status", "find_online_arcades"),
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
    ("app.services.arcades.arcade_nudge", "publish_nudge"),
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


# Every place that enforces a claim deadline or sets one names the function it uses.
CLAIM_DEADLINE_USES = [
    (claim_commands, "expire_unclaimed_commands"),
    (get_session, "expire_unclaimed_commands"),
    (list_arcades, "expire_unclaimed_commands"),
    (list_actions, "expire_unclaimed_commands"),
    (report_finished, "claim_deadline_for"),
    (queue_start_commands, "claim_deadline_for"),
]

# Every other helper that an outline outside start_session names.
OTHER_NAMED_FUNCTIONS = [
    (
        claim_commands,
        "app.services.commands.procedure_scripts",
        "load_procedure_script",
    ),
    (claim_commands, "app.services.sessions.webdav_tokens", "issue_webdav_token"),
]


@pytest.mark.parametrize(("caller", "function_name"), CLAIM_DEADLINE_USES)
def test_a_claim_deadline_function_exists_and_its_caller_names_it(
    caller: object, function_name: str
) -> None:
    function = getattr(command_deadlines, function_name)

    assert callable(function)
    assert function.__doc__
    assert f"`{function_name}`" in inspect.getsource(caller)


@pytest.mark.parametrize(
    ("caller", "module_name", "function_name"), OTHER_NAMED_FUNCTIONS
)
def test_a_helper_named_outside_start_session_exists_and_is_documented(
    caller: object, module_name: str, function_name: str
) -> None:
    function = getattr(import_module(module_name), function_name)

    assert callable(function)
    assert function.__doc__
    assert f"`{function_name}`" in inspect.getsource(caller)
