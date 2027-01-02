"""Sessions and the command queue that drives them.

Collections:
    sessions  Session
    commands  Command
"""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

from app.models.database.shared_models import MongoDocument, Value

# "starting": the start commands are running. "running": the launch command reported that the game is up. "stopping": the end commands are running.
# "ended": the saves are stored and the mount is gone. "failed": a command failed, and `error` on the session says which and why.
SessionStatus = Literal["starting", "running", "stopping", "ended", "failed"]

# What a command's script does on the arcade (docs/arcade-architecture.md, Commands).
# A session starts with boot, network, mount, cache, configure, stream, apply and launch, with install before launch for a PC game that needs it. It ends with stop, flush and unmount.
# "apply" makes the session use its controller mapping, hotkeys and shader. "action" carries out one action of the emulator or a tool. "shutdown" stops the environment that all sessions of an arcade share.
CommandKind = Literal[
    "boot",
    "network",
    "mount",
    "cache",
    "configure",
    "stream",
    "install",
    "launch",
    "stop",
    "flush",
    "unmount",
    "shutdown",
    "apply",
    "action",
]

# Why a command was queued, which is how the session's page groups commands.
# "start" and "end": the session's start and end. "change": a switched controller mapping, hotkey profile or shader.
# "addition": a game, save slot or tool added during play. "action": an action the user started.
CommandPurpose = Literal["start", "end", "change", "addition", "action"]

# "queued": a command it depends on has not succeeded yet. "released": the agent can claim it. "claimed": the agent is running its script.
# "succeeded": the script exited with code 0 after a result marker. "failed": the script exited any other way. "cancelled": the server withdrew it, or the agent killed the script because the server asked.
# "lost": the script is gone without an exit status. "refused": the agent did not start the script, for example because the signature check failed. "expired": the agent did not claim it before its claim deadline.
CommandStatus = Literal[
    "queued",
    "released",
    "claimed",
    "succeeded",
    "failed",
    "cancelled",
    "lost",
    "refused",
    "expired",
]


class SessionFile(BaseModel):
    """One file the session WebDAV serves for a game or a save, as the owning API listed it."""

    # Written by: create_session, update_session, write_webdav_file
    # Read by: read_webdav_file
    file_id: str = Field(
        description="The file's identifier in the Games API or the Saves API, which resolves its download link."
    )
    # Written by: create_session, update_session, write_webdav_file, move_webdav_path
    # Read by: list_webdav_path, read_webdav_file, stat_webdav_file, claim_agent_commands
    relative_path: str = Field(
        description="The file's path inside the game's or the save's folder."
    )
    # Written by: create_session, update_session, write_webdav_file
    # Read by: list_webdav_path, stat_webdav_file
    size_bytes: int = Field(description="The size of the file.")
    # Written by: create_session, update_session
    # Read by: claim_agent_commands
    role: str | None = Field(
        default=None,
        description="What the Games API says the file is for, such as the file the emulator is given. None for a save file.",
    )


class SessionSave(BaseModel):
    """The save slot a session holds checked out for one game, with what the Saves API answered."""

    # Written by: create_session, update_session
    # Read by: get_session, write_webdav_file, finish_agent_command
    slot_id: str = Field(description="The Saves API save slot.")
    # Written by: create_session, update_session
    # Read by: write_webdav_file, create_agent_command_marker, finish_agent_command
    lease_id: str = Field(
        description="The lease the checkout gave, under which the session saves and which is released when the session ends."
    )
    # Written by: create_session, update_session, write_webdav_file, create_agent_command_marker
    # Read by: create_agent_command_marker
    lease_expires_at: datetime | None = Field(
        default=None,
        description="When the lease ends unless it is renewed. A save renews it, and so does a progress report of the agent.",
    )
    # Written by: create_session, update_session
    # Read by: get_session
    base_version_id: str | None = Field(
        default=None,
        description="The slot's version at the checkout. None for a slot that was empty.",
    )
    # Written by: create_session, update_session, write_webdav_file, move_webdav_path, delete_webdav_path
    # Read by: list_webdav_path, read_webdav_file, stat_webdav_file
    files: list[SessionFile] = Field(
        default_factory=list,
        description="The save's files as the session WebDAV serves them now: those of the checkout, then those of the session's latest save.",
    )
    # Written by: write_webdav_file, finish_agent_command
    # Read by: get_session
    latest_version_id: str | None = Field(
        default=None,
        description="The version the session's latest save made. None while the session has not saved.",
    )
    # Written by: write_webdav_file, finish_agent_command
    # Read by: get_session
    latest_branch_id: str | None = Field(
        default=None, description="The branch of that version."
    )


class SessionGame(BaseModel):
    """One game of a session, with the release that is served and the save slot chosen for it."""

    # Written by: create_session, update_session
    # Read by: get_session, list_sessions, list_webdav_path
    game_id: str = Field(description="The Games API library item.")
    # Written by: create_session, update_session
    # Read by: get_session
    release_id: str = Field(
        description="The release of the game that the session serves: the one the request chose, or the preferred or most recently added one."
    )
    # Written by: create_session
    # Read by: get_session, list_sessions, claim_agent_commands
    is_launch_game: bool = Field(
        default=False,
        description="True for the one game the emulator starts. The other games are only served.",
    )
    # Written by: create_session, update_session
    # Read by: list_webdav_path, read_webdav_file, stat_webdav_file, claim_agent_commands
    files: list[SessionFile] = Field(
        default_factory=list,
        description="The files of the release, listed by the Games API when the game joined the session.",
    )
    # Written by: create_session, update_session
    # Read by: claim_agent_commands
    executable_path: str | None = Field(
        default=None,
        description="The executable a PC launch game starts with, read from its release.",
    )
    # Written by: create_session, update_session
    # Read by: get_session, list_webdav_path, write_webdav_file, finish_agent_command
    save: SessionSave | None = Field(
        default=None,
        description="The game's save slot. None means the game is played without one, which only a game other than the launch game can be.",
    )


class SessionTool(BaseModel):
    """A tool the user selected for a session."""

    # Written by: create_session, update_session
    # Read by: get_session, claim_agent_commands, create_session_action, list_webdav_path
    tool_id: str = Field(description="The tool.")
    # Written by: create_session, update_session
    # Read by: get_session, claim_agent_commands, list_webdav_path
    release_id: str | None = Field(
        default=None,
        description="The tool's release, which is its default release when the session started. None for a tool without releases.",
    )
    # Written by: create_session, update_session
    # Read by: get_session, claim_agent_commands
    option_values: dict[str, Value] = Field(
        default_factory=dict,
        description="The value of each option of the tool, by option name, with defaults filled in.",
    )


class SessionConnection(BaseModel):
    """What a player's client needs to connect to the session's stream, next to the arcade's addresses."""

    # Written by: finish_agent_command
    # Read by: get_session
    pairing_pin: str | None = Field(
        default=None,
        description="The Punktfunk pairing PIN, which the stream command reports.",
    )
    # Written by: finish_agent_command
    # Read by: get_session
    port: int | None = Field(default=None, description="The Punktfunk port.")
    # Written by: create_agent_command_marker, finish_agent_command
    # Read by: get_session
    tailnet_approval_url: str | None = Field(
        default=None,
        description="Set while the arcade waits to be let into the user's tailnet. The user opens this link once per arcade.",
    )


class Session(MongoDocument):
    """One play session on one arcade: what the user chose in the Session Builder, and how far the session has got. `id` is generated and is safe in a systemd unit name. The session starts at `created_at`.

    Index: (user_id, status), (arcade_id, status).
    """

    # Written by: create_session
    # Read by: every function of the Sessions Route
    user_id: str = Field(description="The user who plays.")
    # Written by: create_session
    # Read by: get_session, list_sessions, list_arcades, stop_session, update_session, create_session_action
    arcade_id: str = Field(description="The arcade the session runs on.")
    # Written by: create_session
    # Read by: get_session, update_session, claim_agent_commands
    platform: str = Field(
        description="The platform of the session's games, which are all on one platform."
    )
    # Written by: create_session, update_session
    # Read by: get_session, list_sessions, claim_agent_commands, and every function of the WebDAV Route
    games: list[SessionGame] = Field(
        description="The session's games. Exactly one is the launch game, and a game is never removed."
    )
    # Written by: create_session
    # Read by: get_session, update_session, create_session_action, claim_agent_commands, list_webdav_path
    emulator_id: str = Field(
        description="The emulator that plays the launch game. For a PC game it is the runner the Arcade API picked."
    )
    # Written by: create_session
    # Read by: get_session, claim_agent_commands, list_webdav_path
    emulator_release_id: str | None = Field(
        default=None,
        description="The emulator's release. None for a runner that is part of the Gamer image.",
    )
    # Written by: create_session, update_session
    # Read by: get_session, create_session_action, claim_agent_commands, list_webdav_path
    tools: list[SessionTool] = Field(
        default_factory=list,
        description="The session's tools. A tool is never removed.",
    )
    # Written by: create_session
    # Read by: get_session, claim_agent_commands
    emulator_configuration_id: str | None = Field(
        default=None,
        description="The emulator configuration. None means the emulator's own defaults. It cannot change during play.",
    )
    # Written by: create_session, update_session
    # Read by: get_session, claim_agent_commands
    controller_mapping_id: str | None = Field(
        default=None,
        description="The controller mapping. None means the default mapping of the emulator's definition.",
    )
    # Written by: create_session, update_session
    # Read by: get_session, claim_agent_commands
    hotkey_profile_id: str | None = Field(
        default=None,
        description="The hotkey profile. None means Gamer's default bindings.",
    )
    # Written by: create_session, update_session
    # Read by: get_session, claim_agent_commands
    shader_id: str | None = Field(
        default=None,
        description="The shipped shader the session uses with its default parameters. At most one of `shader_id` and `shader_preset_id` is set, and neither means no shader.",
    )
    # Written by: create_session, update_session
    # Read by: get_session, claim_agent_commands
    shader_preset_id: str | None = Field(
        default=None, description="The user's shader preset the session uses."
    )
    # Written by: create_session, stop_session, get_session, finish_agent_command
    # Read by: get_session, list_sessions, list_arcades, stop_session, update_session, create_session_action
    status: SessionStatus = Field(
        default="starting", description="How far the session has got."
    )
    # Written by: finish_agent_command, get_session
    # Read by: get_session
    error: str | None = Field(
        default=None,
        description='Which command failed and why, when `status` is "failed".',
    )
    # Written by: create_agent_command_marker, finish_agent_command
    # Read by: get_session
    connection: SessionConnection = Field(
        default_factory=SessionConnection,
        description="The Punktfunk connection details.",
    )
    # Written by: finish_agent_command, get_session
    # Read by: get_session, list_sessions
    ended_at: datetime | None = Field(
        default=None, description="When the session ended or failed."
    )


class CommandAction(BaseModel):
    """What the user asked for, on a command of kind "action"."""

    # Written by: create_session_action
    # Read by: list_session_actions, claim_agent_commands
    action_id: str = Field(
        description="The action: the name of a shipped action of the session's emulator, or the identifier of an action of a tool or of one the user added."
    )
    # Written by: create_session_action
    # Read by: list_session_actions, claim_agent_commands
    tool_id: str | None = Field(
        default=None,
        description="The tool whose action this is. None for an action of the emulator.",
    )
    # Written by: create_session_action
    # Read by: list_session_actions, claim_agent_commands
    parameter_values: dict[str, Value] = Field(
        default_factory=dict, description="The value of each parameter of the action."
    )


class Command(MongoDocument):
    """One procedure for an Arcade Agent to run, in the command queue. `id` is generated and is safe in a systemd unit name.

    The queue is the source of truth, and a Redis nudge only tells the agent to ask. The signed envelope is not stored, because it is made at each claim so that its expiry counts from the claim.

    Index: (arcade_id, status), (session_id, created_at).
    """

    # Written by: create_session, stop_session, update_session, create_session_action
    # Read by: claim_agent_commands, create_agent_command_marker, finish_agent_command
    arcade_id: str = Field(description="The arcade that runs the command.")
    # Written by: create_session, stop_session, update_session, create_session_action
    # Read by: get_session, list_session_actions, finish_agent_command
    session_id: str | None = Field(
        default=None,
        description='The session the command belongs to. None for a command of the arcade itself, such as "shutdown".',
    )
    # Written by: create_session, stop_session, update_session, create_session_action
    # Read by: get_session, claim_agent_commands, finish_agent_command
    kind: CommandKind = Field(description="Which procedure script runs.")
    # Written by: create_session, stop_session, update_session, create_session_action
    # Read by: get_session, list_session_actions
    purpose: CommandPurpose = Field(description="Why the command was queued.")
    # Written by: create_session_action
    # Read by: list_session_actions, claim_agent_commands
    action: CommandAction | None = Field(
        default=None, description='Set only when `kind` is "action".'
    )
    # Written by: create_session, stop_session, update_session, create_session_action
    # Read by: claim_agent_commands
    parameters: dict[str, Any] = Field(
        default_factory=dict,
        description="The values the script gets, as the procedure's parameters model writes them. A secret, such as a Steam login, is not stored here. It is fetched at the claim.",
    )
    # Written by: create_session, stop_session, update_session
    # Read by: finish_agent_command
    depends_on: list[str] = Field(
        default_factory=list,
        description="The commands that must succeed before this one is released.",
    )
    # Written by: create_session, stop_session, update_session, create_session_action, claim_agent_commands, finish_agent_command, get_session
    # Read by: get_session, list_session_actions, claim_agent_commands, finish_agent_command
    status: CommandStatus = Field(
        default="queued", description="Where the command is in the queue."
    )
    # Written by: stop_session
    # Read by: claim_agent_commands
    cancel_requested: bool = Field(
        default=False,
        description="The server wants a claimed command's script killed. The agent learns of it from its next claim call.",
    )
    # Written by: create_agent_command_marker
    # Read by: create_agent_command_marker
    last_marker_sequence: int = Field(
        default=0,
        description="The highest marker sequence recorded. A marker with a sequence that is not higher was already recorded and is ignored.",
    )
    # Written by: create_agent_command_marker
    # Read by: get_session, list_session_actions
    progress: dict[str, Any] | None = Field(
        default=None, description="The script's latest progress marker."
    )
    # Written by: create_agent_command_marker, finish_agent_command
    # Read by: get_session, list_session_actions, finish_agent_command
    result: dict[str, Any] | None = Field(
        default=None, description="The script's result marker."
    )
    # Written by: finish_agent_command
    # Read by: get_session
    exit_code: int | None = Field(default=None, description="The script's exit code.")
    # Written by: finish_agent_command
    # Read by: get_session
    log_tail: str = Field(
        default="",
        description="The end of the script's log, which the session's page shows when the command fails.",
    )
    # Written by: create_session, stop_session, update_session, create_session_action, finish_agent_command
    # Read by: claim_agent_commands, get_session
    claim_deadline_at: datetime | None = Field(
        default=None,
        description='When a released command stops being claimable and becomes "expired". None while the command is queued, and for a command that is right to run however late, such as "unmount".',
    )
    # Written by: claim_agent_commands
    # Read by: get_session
    claimed_at: datetime | None = Field(
        default=None, description="When the agent claimed the command."
    )
    # Written by: finish_agent_command, get_session
    # Read by: get_session, list_session_actions
    finished_at: datetime | None = Field(
        default=None, description="When the command reached a final status."
    )
