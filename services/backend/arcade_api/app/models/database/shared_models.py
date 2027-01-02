"""What several database models of the Arcade API embed: the stored document base, and the releases, packages and actions that both emulators and tools have."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

# The operating system and CPU a package is built for, and that an arcade's sessions run on.
HostOS = Literal["windows", "macos", "linux"]
HostArch = Literal["x86_64", "arm64"]

# The type of a value the user fills in: a tool option or a parameter of a command action.
ValueType = Literal["boolean", "number", "text", "choice"]
Value = bool | float | str


class MongoDocument(BaseModel):
    """A stored document. `id` is a field of the document under a unique index, because `gamer_shared.database.MongoCollection` stores a model's `model_dump()` and never reads MongoDB's own `_id` back."""

    # Written by: the function that creates the document
    # Read by: every function that reads the document
    id: str = Field(description="The document's identifier.")
    # Written by: the function that creates the document
    # Read by: the list functions, to order their results
    created_at: datetime = Field(description="When the document was created.")
    # Written by: every function that creates or changes the document
    # Read by: none
    updated_at: datetime = Field(description="When the document last changed.")


class LaunchSpec(BaseModel):
    """How an executable is started. Arguments and environment values are templates with placeholders such as {rom}, {config_dir} and, for a tool, one placeholder per option of the tool."""

    # Written by: create_emulator_release, create_tool_release, update_tool_release
    # Read by: get_emulator_release, get_tool_release, get_tool, claim_agent_commands
    arguments: list[list[str]] = Field(
        default_factory=list,
        description='Groups of words added to the command line together, such as ["-s", "{state}"]. A group is left out when one of its placeholders has no value in the session.',
    )
    # Written by: create_emulator_release, create_tool_release, update_tool_release
    # Read by: get_emulator_release, get_tool_release, get_tool, claim_agent_commands
    environment: dict[str, str] = Field(
        default_factory=dict,
        description="Environment variables for the process. A variable is left out when its placeholder has no value.",
    )


class Package(BaseModel):
    """A release built for one operating system and CPU, whose file the Storage API holds."""

    # Written by: create_emulator_package, create_tool_package
    # Read by: get_emulator_release, get_tool_release, delete_emulator_package, delete_tool_package
    id: str = Field(description="The package's identifier, unique across all releases.")
    # Written by: create_emulator_package, create_tool_package
    # Read by: get_emulator_release, get_tool_release, create_session, update_session
    os: HostOS = Field(description="The operating system the package runs on.")
    # Written by: create_emulator_package, create_tool_package
    # Read by: get_emulator_release, get_tool_release, create_session, update_session
    arch: HostArch = Field(description="The CPU the package is built for.")
    # Written by: create_emulator_package, create_tool_package
    # Read by: read_webdav_file, delete_emulator_package, delete_tool_package, delete_emulator_release, delete_tool_release, delete_tool
    storage_file_id: str = Field(
        description="The Storage API file that holds the package."
    )
    # Written by: create_emulator_package, create_tool_package
    # Read by: get_emulator_release, get_tool_release, list_webdav_path, stat_webdav_file, claim_agent_commands
    size_bytes: int = Field(description="The size of the package file.")
    # Written by: create_emulator_package, create_tool_package
    # Read by: claim_agent_commands
    sha256: str = Field(
        description="The SHA-256 of the package file, hex, which names the file in the arcade's package store."
    )
    # Written by: create_emulator_package, create_tool_package
    # Read by: get_emulator_release, get_tool_release, claim_agent_commands
    is_unpacked: bool = Field(
        description="True for an archive that the arcade unpacks. False for a single executable or AppImage that is run as it is."
    )
    # Written by: create_emulator_package, create_tool_package
    # Read by: get_emulator_release, get_tool_release, claim_agent_commands
    executable_path: str = Field(
        description='What to run, relative to the package root or the unpacked folder, such as "melonDS.exe".'
    )
    # Written by: update_tool_release
    # Read by: get_tool_release, claim_agent_commands
    launch: LaunchSpec | None = Field(
        default=None,
        description="Replaces the release's launch for this package. None means the release's launch applies. Only a tool the user created can have one.",
    )


class Release(BaseModel):
    """One version of an emulator or a tool, with a package per operating system and CPU it supports."""

    # Written by: create_emulator_release, create_tool_release
    # Read by: get_emulator, get_tool, get_emulator_release, get_tool_release, delete_emulator_release, delete_tool_release, create_emulator_package, create_tool_package, get_session
    id: str = Field(
        description="The release's identifier, unique across all emulators and tools."
    )
    # Written by: create_emulator_release, create_tool_release
    # Read by: get_emulator, get_tool, get_emulator_release, get_tool_release, get_session, list_webdav_path
    version: str = Field(
        description='The version the user gave, such as "1.0". It selects the part of a shipped definition that covers this release.'
    )
    # Written by: create_emulator_package, create_tool_package, delete_emulator_package, delete_tool_package
    # Read by: list_emulators, get_emulator, get_tool, get_emulator_release, get_tool_release, create_session, update_session, claim_agent_commands
    packages: list[Package] = Field(
        default_factory=list,
        description="The packages of the release, at most one for each pair of operating system and CPU.",
    )
    # Written by: create_emulator_release, create_tool_release, update_tool_release
    # Read by: get_emulator_release, get_tool_release, get_tool, claim_agent_commands
    launch: LaunchSpec = Field(
        default_factory=LaunchSpec,
        description="How the release's executable is started. A release of a shipped emulator or tool copies it from the definition when the release is created.",
    )


class KeyPress(BaseModel):
    """A key pressed on the arcade to carry out an action."""

    # Written by: create_emulator_release, create_emulator_action, update_emulator_action, create_tool_action, update_tool_action
    # Read by: get_emulator, get_tool, claim_agent_commands
    key: str = Field(description='The key, such as "F5".')
    # Written by: create_emulator_release, create_emulator_action, update_emulator_action, create_tool_action, update_tool_action
    # Read by: get_emulator, get_tool, claim_agent_commands
    modifiers: list[str] = Field(
        default_factory=list,
        description='The modifier keys held with the key, such as ["ctrl", "shift"].',
    )
    # Written by: create_tool_action, update_tool_action
    # Read by: get_tool, claim_agent_commands
    target_window: Literal["emulator", "tool"] = Field(
        default="emulator",
        description="The window that gets the key press. An emulator's action always goes to the emulator's window.",
    )


class ActionParameter(BaseModel):
    """One value the user gives when starting a command action."""

    # Written by: create_emulator_action, update_emulator_action, create_tool_action, update_tool_action
    # Read by: get_emulator, get_tool, get_session, create_session_action
    name: str = Field(
        description="The parameter's name, which is also its placeholder in the command."
    )
    # Written by: create_emulator_action, update_emulator_action, create_tool_action, update_tool_action
    # Read by: get_emulator, get_tool, get_session, create_session_action
    type: ValueType = Field(description="The type of the value.")
    # Written by: create_emulator_action, update_emulator_action, create_tool_action, update_tool_action
    # Read by: get_emulator, get_tool, get_session, create_session_action
    choices: list[str] = Field(
        default_factory=list,
        description='The allowed values when `type` is "choice".',
    )
    # Written by: create_emulator_action, update_emulator_action, create_tool_action, update_tool_action
    # Read by: get_emulator, get_tool, get_session, create_session_action
    default: Value | None = Field(
        default=None,
        description="The value used when the user gives none. None means the user must give one.",
    )


class Action(BaseModel):
    """Something the user can start during play, from a hotkey or from the web app. It is carried out on the arcade as a key press or as a command, and exactly one of `key_press` and `command` is set."""

    # Written by: create_emulator_action, create_tool_action
    # Read by: get_emulator, get_tool, get_session, list_hotkey_profile_actions, update_emulator_action, update_tool_action, delete_emulator_action, delete_tool_action, create_hotkey_profile_binding, update_hotkey_profile_binding, create_session_action
    id: str = Field(
        description="The action's identifier, unique across all emulators and tools. A hotkey binding names the action by it."
    )
    # Written by: create_emulator_action, update_emulator_action, create_tool_action, update_tool_action
    # Read by: get_emulator, get_tool, get_session, list_hotkey_profile_actions, get_hotkey_profile, create_emulator_action, create_tool_action
    name: str = Field(
        description="The name the user sees, unique within the emulator or tool."
    )
    # Written by: create_emulator_action, update_emulator_action, create_tool_action, update_tool_action
    # Read by: get_emulator, get_tool, claim_agent_commands, create_emulator_action
    key_press: KeyPress | None = Field(
        default=None, description="The key press that carries out the action."
    )
    # Written by: create_emulator_action, update_emulator_action, create_tool_action, update_tool_action
    # Read by: get_emulator, get_tool, claim_agent_commands
    command: str | None = Field(
        default=None,
        description="The command that carries out the action, with one placeholder per parameter.",
    )
    # Written by: create_emulator_action, update_emulator_action, create_tool_action, update_tool_action
    # Read by: get_emulator, get_tool, get_session, create_session_action, claim_agent_commands
    parameters: list[ActionParameter] = Field(
        default_factory=list,
        description="The parameters of a command action. Empty for a key press.",
    )
    # Written by: create_emulator_action, update_emulator_action, create_tool_action, update_tool_action
    # Read by: get_emulator, get_tool, get_session, create_session
    platforms: list[str] = Field(
        default_factory=list,
        description="The platforms the action is limited to. Empty means every platform of the emulator or tool.",
    )
