"""Tools, which run next to the emulator during a session.

Gamer ships a definition for some tools, loaded from the service's own files when the service starts and not stored, as for emulators (emulator_models.py). A user can also create tools.

Collections:
    tools  Tool
"""

from typing import Literal

from pydantic import BaseModel, Field

from app.models.database.shared_models import (
    Action,
    HostOS,
    MongoDocument,
    Release,
    Value,
    ValueType,
)

# When a tool runs relative to the emulator.
# "before_launch": a command that prepares something and exits. "around_emulator": its arguments go before the emulator's command and its environment is merged into the emulator's, as libfaketime needs.
# "alongside": its own process for the length of the session. "loaded_by_emulator": no process runs, and the emulator loads the tool's placed files itself, as Azahar loads PokeReader's 3GX plugin.
ToolTiming = Literal[
    "before_launch", "around_emulator", "alongside", "loaded_by_emulator"
]


class ToolOption(BaseModel):
    """A value the user chooses for a tool in the Session Builder. The option's name is a placeholder in the launch command of the tool's releases."""

    # Written by: create_tool_option
    # Read by: get_tool, update_tool_option, delete_tool_option
    id: str = Field(description="The option's identifier, unique across all tools.")
    # Written by: create_tool_option, update_tool_option
    # Read by: get_tool, get_tool_release, create_session, update_session, claim_agent_commands
    name: str = Field(description="The option's name, unique within the tool.")
    # Written by: create_tool_option, update_tool_option
    # Read by: get_tool, create_session, update_session
    type: ValueType = Field(description="The type of the value.")
    # Written by: create_tool_option, update_tool_option
    # Read by: get_tool, create_session, update_session
    choices: list[str] = Field(
        default_factory=list,
        description='The allowed values when `type` is "choice".',
    )
    # Written by: create_tool_option, update_tool_option
    # Read by: get_tool, create_session, update_session
    default: Value | None = Field(
        default=None, description="The value a session gets when the user sets none."
    )


class FilePlacement(BaseModel):
    """A file of a release's package that must sit at a fixed path inside the emulator's folders before launch, as a 3GX plugin must. The session WebDAV serves the file at the destination, so nothing is copied."""

    # Written by: create_tool_release, update_tool_release
    # Read by: get_tool_release, list_webdav_path, read_webdav_file
    source: str = Field(
        description="The file's path relative to the package root or the unpacked folder."
    )
    # Written by: create_tool_release, update_tool_release
    # Read by: get_tool_release, list_webdav_path, read_webdav_file
    destination: str = Field(
        description='Where the emulator expects the file, as a template such as "{user_dir}/sdmc/luma/plugins/default.3gx".'
    )
    # Written by: create_tool_release, update_tool_release
    # Read by: get_tool_release, list_webdav_path
    emulator_ids: list[str] = Field(
        default_factory=list,
        description="The emulators the placement applies to. Empty means every emulator the tool works with.",
    )


class ToolRelease(Release):
    """A release of a tool."""

    # Written by: create_tool_release, update_tool_release
    # Read by: get_tool_release, list_webdav_path, read_webdav_file
    placements: list[FilePlacement] = Field(
        default_factory=list,
        description="The files the release places inside the emulator's folders. A release of a shipped tool copies them from the definition.",
    )


class Tool(MongoDocument):
    """A tool of one user: one the user created, or what the user added to a tool Gamer ships.

    For a tool the user created, `id` is generated and the document holds everything. For a shipped tool, `id` is the definition's identifier, such as "timekeeper", and the document holds only the releases and the default release; the fields from `name` to `actions` stay empty because the definition has them. A user who has added no release to a shipped tool has no document for it.

    Unique: (user_id, id). Index: releases.id, releases.packages.id, actions.id, options.id.
    """

    # Written by: create_tool, create_tool_release
    # Read by: every function of the Tools Route, create_session, update_session
    user_id: str = Field(description="The user who owns the tool or its releases.")
    # Written by: create_tool, create_tool_release
    # Read by: list_tools, get_tool, and every function of the Tools Route that changes a tool, to refuse a change to a shipped tool
    is_shipped: bool = Field(
        default=False,
        description="True when the document belongs to a tool Gamer ships, which the user cannot change apart from its releases and default release.",
    )
    # Written by: create_tool, update_tool
    # Read by: list_tools, get_tool, get_session
    name: str | None = Field(default=None, description="The name the user sees.")
    # Written by: create_tool, update_tool
    # Read by: list_tools, get_tool
    description: str | None = Field(default=None, description="What the tool is for.")
    # Written by: create_tool, update_tool
    # Read by: get_tool, create_session, update_session, claim_agent_commands
    timing: ToolTiming | None = Field(
        default=None, description="When the tool runs relative to the emulator."
    )
    # Written by: create_tool, update_tool
    # Read by: get_tool, create_session, update_session
    operating_systems: list[HostOS] = Field(
        default_factory=list,
        description="The operating systems the tool works on, matched against what an arcade's sessions run on. Empty means every one.",
    )
    # Written by: create_tool, update_tool
    # Read by: get_tool, create_session, update_session
    platforms: list[str] = Field(
        default_factory=list,
        description="The platforms the tool works with. Empty means every platform.",
    )
    # Written by: create_tool, update_tool
    # Read by: get_tool, create_session, update_session
    emulator_ids: list[str] = Field(
        default_factory=list,
        description="The emulators and runners the tool works with. Empty means every one.",
    )
    # Written by: create_tool_option, update_tool_option, delete_tool_option
    # Read by: get_tool, get_tool_release, create_session, update_session, claim_agent_commands
    options: list[ToolOption] = Field(
        default_factory=list, description="The options of the tool."
    )
    # Written by: create_tool_action, update_tool_action, delete_tool_action
    # Read by: get_tool, get_session, list_hotkey_profile_actions, create_session, create_session_action, claim_agent_commands
    actions: list[Action] = Field(
        default_factory=list,
        description="What the user can ask the tool to do during play.",
    )
    # Written by: create_tool_release, update_tool_release, delete_tool_release, create_tool_package, delete_tool_package
    # Read by: get_tool, get_tool_release, create_session, update_session, claim_agent_commands, list_webdav_path, read_webdav_file
    releases: list[ToolRelease] = Field(
        default_factory=list,
        description="The releases of the tool. Empty for a tool that needs no package.",
    )
    # Written by: update_tool, create_tool_release, delete_tool_release
    # Read by: get_tool, create_session, update_session
    default_release_id: str | None = Field(
        default=None,
        description="The release a session gets. The first release becomes the default, and deleting the default release clears it.",
    )
