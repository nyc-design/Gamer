# arcade_api/app/services/tools/tool_methods.py

"""Whether a tool the user turned on in Tools Selection can run in a session."""

from gamer_shared.contracts.arcade_contracts import ToolSelection
from jsonschema.exceptions import best_match
from jsonschema.validators import validator_for

from app.models.database.session_models import Arcade
from app.models.database.tool_models import Tool
from app.services.shared.release_lookup import find_package, find_release


# IMPLEMENTED: check_tool_selection
def check_tool_selection(
    tool: Tool,
    selection: ToolSelection,
    emulator_id: str | None,
    runner_id: str | None,
    platform: str,
    arcade: Arcade,
) -> str | None:
    """Checks one selected tool against the session it is selected for. Returns None when the tool can run in the session, and otherwise one sentence that says why it cannot, e.g. "The tool timekeeper does not support the emulator melonds."

    `tool` is the tool record that the selection names. `selection` holds the version the user chose, where None means the tool's `default_version`, and the options, which must fit the tool's `options_schema`. `emulator_id` is the session's emulator, and `runner_id` is the session's runner when the session plays a PC game. Exactly one of them is set, and the tool must support it. `platform` is the session's platform, which the tool must support too. `arcade` is the arcade the session plays on: the tool must list the arcade's `os`, and a tool that has releases must have a package of the chosen release for the arcade's `os` and `arch`.
    """

    # Return a sentence that names the tool when the tool is disabled.

    if not tool.is_enabled:
        return f"The tool {tool.id} is disabled."

    # Return a sentence when the tool lists emulators or runners and the session's emulator or runner is not one of them. A tool that lists neither works with all of them. Likewise return a sentence when the tool lists platforms and `platform` is not one of them.

    if tool.emulators or tool.runners:
        if emulator_id is not None and emulator_id not in tool.emulators:
            return f"The tool {tool.id} does not support the emulator {emulator_id}."

        if runner_id is not None and runner_id not in tool.runners:
            return f"The tool {tool.id} does not support the runner {runner_id}."

    if tool.platforms and platform not in tool.platforms:
        return f"The tool {tool.id} does not support the platform {platform}."

    # Return a sentence when the arcade's `os` is not in the tool's `host_os`.

    if arcade.os not in tool.host_os:
        return f"The tool {tool.id} does not run on {arcade.os}, which is what the arcade {arcade.name} plays on."

    # Check `selection.options` against the tool's `options_schema` with the `jsonschema` package, and return the first validation message as a sentence when they do not fit. An empty schema accepts any options. The package is a new dependency of the Arcade API.

    validator = validator_for(tool.options_schema)(tool.options_schema)
    options_error = best_match(validator.iter_errors(selection.options))

    if options_error is not None:
        return f"The options for the tool {tool.id} do not fit at {options_error.json_path}: {options_error.message}."

    # For a tool that has releases, choose the version: `selection.version` when it is set, otherwise the tool's `default_version`. Look the release up with `find_release` and its package for the arcade's `os` and `arch` with `find_package`, and return a sentence when either finds nothing. A tool without releases needs no package, because the command scripts implement it.

    if tool.releases:
        version = selection.version or tool.default_version

        if version is None:
            return f"The tool {tool.id} has no default version, so a version must be chosen."

        release = find_release(tool.releases, version)

        if release is None:
            return f"The tool {tool.id} has no version {version}."

        if find_package(release, arcade.os, arcade.arch) is None:
            return f"Version {version} of the tool {tool.id} has no package for {arcade.os} on {arcade.arch}."

    # Return None, because the tool can run in the session.

    return None
