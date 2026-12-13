# runtime_api/app/services/tools/tool_selection.py

"""Whether a tool the user turned on in Tools Selection can run in a session."""

from gamer_shared.contracts.runtime_contracts import ToolSelection

from app.models.database.session_models import Runtime
from app.models.database.tool_models import Tool


# STUB: check_tool_selection
def check_tool_selection(
    tool: Tool,
    selection: ToolSelection,
    emulator_id: str,
    platform: str,
    runtime: Runtime,
) -> str | None:
    """Checks one selected tool against the session it is selected for. Returns None when the tool can run in the session, and otherwise one sentence that says why it cannot, e.g. "The tool timekeeper does not support the emulator melonds."

    `tool` is the tool record that the selection names. `selection` holds the version the user chose, where None means the tool's `default_version`, and the options, which must fit the tool's `options_schema`. `emulator_id` and `platform` are the session's emulator and platform, which the tool must support. `runtime` is the runtime the session plays on: the tool must list the runtime's `os`, and a tool that has releases must have a package of the chosen release for the runtime's `os` and `arch`.
    """

    raise NotImplementedError
