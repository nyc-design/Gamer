# gamer_shared/contracts/runtime_contracts.py

"""What the Runtime API's routes take and return.

Runtime Route, called by the Runtime Agent on a runtime host::

    POST /api/runtimes/{runtime_id}/commands/claim                  ClaimCommandsRequest -> ClaimCommandsResult
    POST /api/runtimes/{runtime_id}/commands/{command_id}/markers   ReportMarkersRequest -> 204
    POST /api/runtimes/{runtime_id}/commands/{command_id}/finished  ReportFinishedRequest -> 204

Session Route, called by the Client API for a user::

    GET  /api/sessions/runtimes            -> list[RuntimeSummary]
    POST /api/sessions                     StartSessionRequest -> SessionDetails
    GET  /api/sessions                     -> list[SessionDetails]
    GET  /api/sessions/{session_id}        -> SessionDetails
    POST /api/sessions/{session_id}/stop   -> SessionDetails

The Emulator, Tools, Configurations and WebDAV Routes have no contracts yet.

On the Session Route the acting user is not in any request body. The Client API sends it as the ``X-User-Id`` header.

Layout: shared types first, then one section per route and, inside it, one block per endpoint headed by its method and path, request model before response model.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

# --- shared types ---

HostOS = Literal["windows", "macos", "linux"]
HostArch = Literal["x86_64", "arm64"]

# What a command's script does. The first five start a session and the last three end it (docs/runtime-architecture.md, Flows).
CommandKind = Literal[
    "mount", "cache", "configure", "stream", "launch", "stop", "flush", "unmount"
]

# Where a command is in the queue.
# "queued": a command it depends on has not succeeded yet. "released": the Runtime Agent can claim it. "claimed": the agent has it and is running its script.
# "succeeded": the script exited with code 0 after printing a result marker. "failed": the script exited any other way. "cancelled": the agent killed the script because the server asked, or the server withdrew the command before the agent claimed it.
# "lost": the agent restarted and found the command claimed but not running. The agent does not run it again, because a script such as launch is not safe to repeat.
CommandStatus = Literal[
    "queued", "released", "claimed", "succeeded", "failed", "cancelled", "lost"
]

# "starting": the start commands are running. "running": the launch script reported that the emulator is up. "stopping": the end commands are running.
# "ended": the save was finalized and the mount is gone. "failed": a command failed, and `error` on the session says which and why.
SessionStatus = Literal["starting", "running", "stopping", "ended", "failed"]


# --- Runtime Route ---

# POST /api/runtimes/{runtime_id}/commands/claim


class ClaimCommandsRequest(BaseModel):
    """What the Runtime Agent says about itself each time it asks for work. The agent asks on a Redis nudge, on startup, after a reconnect and every 60 seconds, so this call is also how the server knows the runtime is online."""

    agent_version: str


class SignedCommand(BaseModel):
    """One command the Runtime Agent holds, with the signature the agent must verify before running the script.

    The signed message is the UTF-8 text of `command_id`, `runtime_id` (from the URL), `script_sha256` and `expires_at`, in that order, joined by a newline. For example "c1\\nr1\\n9f86d0…\\n1797076800". The agent refuses a command whose signature fails, whose script does not hash to `script_sha256`, or whose `expires_at` has passed.
    """

    command_id: str
    session_id: str | None = (
        None  # the agent passes it to the script as GAMER_SESSION_ID
    )
    kind: CommandKind
    script: str  # the whole Python file, run with `uv run --script`; this command's values are written into it, so the signature covers them
    script_sha256: str  # hex
    expires_at: int  # Unix seconds; the agent may start the script until then, and a script already running is not affected
    signature: str  # Ed25519, base64


class ClaimCommandsResult(BaseModel):
    """Everything the runtime holds, not only what this call released, so an agent that lost a response or restarted gets its work back."""

    commands: list[
        SignedCommand
    ]  # every command in "claimed"; the agent starts the ones it is not running, or reports them as lost after a restart
    cancel_command_ids: list[
        str
    ] = []  # claimed commands whose scripts the agent must kill and report as cancelled


# POST /api/runtimes/{runtime_id}/commands/{command_id}/markers


class Marker(BaseModel):
    """One marker line a script printed, `::<kind>:: <json>` (docs/runtime-architecture.md, Script contract)."""

    kind: Literal["progress", "result"]
    data: dict[str, Any]  # the line's JSON, such as {"stage": "caching", "percent": 40}


class ReportMarkersRequest(BaseModel):
    """Markers in the order the script printed them. The agent may send one per call or several that appeared together."""

    markers: list[Marker] = Field(min_length=1)


# POST /api/runtimes/{runtime_id}/commands/{command_id}/finished


class ReportFinishedRequest(BaseModel):
    """What the Runtime Agent knows about a script that is no longer running. The script's own outcome is its last `result` marker, which was sent before this."""

    # "exited": the script ended by itself. "cancelled": the agent killed it on the server's request. "lost": the agent restarted and is not running it.
    reason: Literal["exited", "cancelled", "lost"]
    exit_code: int | None = None  # None unless the reason is "exited"
    log_tail: str = (
        ""  # the end of the script's output, for the error shown to the user
    )


# --- Session Route ---

# GET /api/sessions/runtimes


class RuntimeSummary(BaseModel):
    """One of the user's runtimes, as Runtime Selection lists it."""

    runtime_id: str
    name: str
    os: HostOS
    arch: HostArch
    agent_version: str | None = None  # None until the agent has asked for work once
    last_seen_at: datetime | None = None
    is_online: bool  # the agent asked for work within the last two minutes


# POST /api/sessions


class ToolSelection(BaseModel):
    """A tool the user turned on in Tools Selection."""

    tool_id: str
    version: str | None = None  # None: the tool's default_version
    options: dict[str, Any] = {}  # checked against the tool's options_schema


class SessionConfigurations(BaseModel):
    """The four kinds of configuration a session uses, each chosen on its own, so one hotkeys configuration serves every emulator and one appearance serves every emulator of a platform.

    Each field is the ID of a configuration of that kind from the Configurations Route. In a request, None means the user's default configuration of that kind. On a stored session, None means the user had no default, so the emulator's own defaults apply.

    Moving overlays, such as an FPS counter or an on-screen controller, are not here. They are tools.
    """

    # The emulator's own settings, such as "mgba-performance". It must be for the session's emulator.
    emulator_configuration_id: str | None = None
    # Shortcuts such as save state, fast forward and exit.
    hotkeys_configuration_id: str | None = None
    # The controller mapping for the session's platform, such as "xbox-gba".
    controller_configuration_id: str | None = None
    # How the picture looks: shader effects, bezels and artwork, such as "gba-authentic".
    appearance_configuration_id: str | None = None


class StartSessionRequest(BaseModel):
    """What the Session Builder collected."""

    runtime_id: str
    game_ids: list[str] = Field(
        min_length=1
    )  # Library API game IDs; the first is the game launched, and all of them must be on one platform
    emulator_id: str
    emulator_version: str | None = (
        None  # None: the version that wrote the state for a state slot, otherwise the emulator's default_version
    )
    save_slot_id: str
    tools: list[ToolSelection] = []
    configurations: SessionConfigurations = Field(default_factory=SessionConfigurations)


class SessionStage(BaseModel):
    """One of the session's commands, as the loading screen shows it."""

    kind: CommandKind
    status: CommandStatus
    progress: dict[str, Any] | None = (
        None  # the script's latest progress marker, such as {"stage": "caching", "percent": 40}
    )


class SessionDetails(BaseModel):
    session_id: str
    status: SessionStatus
    runtime_id: str
    game_ids: list[str]
    platform: str
    emulator_id: str
    emulator_version: str
    save_slot_id: str
    stages: list[SessionStage]  # in the order the commands were queued
    error: str | None = None  # set when status is "failed"
    started_at: datetime
    ended_at: datetime | None = None
