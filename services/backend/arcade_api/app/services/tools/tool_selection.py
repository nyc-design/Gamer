# arcade_api/app/services/tools/tool_selection.py

"""Whether a tool the user turned on in Tools Selection can run in a session."""

from gamer_shared.contracts.arcade_contracts import ToolSelection

from app.models.database.session_models import Arcade
from app.models.database.tool_models import Tool


# STUB: check_tool_selection
def check_tool_selection(
    tool: Tool,
    selection: ToolSelection,
    emulator_id: str,
    platform: str,
    arcade: Arcade,
) -> str | None:
    """Checks one selected tool against the session it is selected for. Returns None when the tool can run in the session, and otherwise one sentence that says why it cannot, e.g. "The tool timekeeper does not support the emulator melonds."

    `tool` is the tool record that the selection names. `selection` holds the version the user chose, where None means the tool's `default_version`, and the options, which must fit the tool's `options_schema`. `emulator_id` and `platform` are the session's emulator and platform, which the tool must support. `arcade` is the arcade the session plays on: the tool must list the arcade's `os`, and a tool that has releases must have a package of the chosen release for the arcade's `os` and `arch`.
    """

    # Return a sentence that names the tool when the tool is disabled.

    # Return a sentence when the tool lists emulators and `emulator_id` is not one of them, and likewise for its platforms and `platform`. An empty list means every emulator or every platform.

    # Return a sentence when the arcade's `os` is not in the tool's `host_os`.

    # Check `selection.options` against the tool's `options_schema` with the `jsonschema` package, and return the first validation message as a sentence when they do not fit. An empty schema accepts any options. The package is a new dependency of the Arcade API.

    # For a tool that has releases, choose the version: `selection.version` when it is set, otherwise the tool's `default_version`. Look the release up with `find_release` and its package for the arcade's `os` and `arch` with `find_package`, and return a sentence when either finds nothing. A tool without releases needs no package, because the command scripts implement it.

    # Return None, because the tool can run in the session.

    raise NotImplementedError
