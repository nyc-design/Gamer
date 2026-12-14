# gamer_shared/contracts/arcade_contracts.py

"""What the Arcade API's routes take and return, for the routes that another Gamer API calls.

Session Route, called by the Client API for a user::

    GET  /api/sessions/arcades            -> list[ArcadeSummary]
    POST /api/sessions                     StartSessionRequest -> SessionDetails
    GET  /api/sessions                     -> list[SessionDetails]
    GET  /api/sessions/{session_id}        -> SessionDetails
    POST /api/sessions/{session_id}/stop   -> SessionDetails
    PATCH /api/sessions/{session_id}/configurations   ChangeSessionConfigurationsRequest -> SessionDetails
    POST /api/sessions/{session_id}/actions           StartActionRequest -> SessionAction
    GET  /api/sessions/{session_id}/actions           -> list[SessionAction]

The Emulator, Tools and Configurations Routes have no contracts yet.

The Arcade Route's contracts are not here. Its only caller is the Arcade Agent, which is written in Rust and cannot import this package, so they live in the Arcade API (``arcade_api/app/models/contracts/command_contracts.py``), together with what each procedure script takes (``procedure_contracts.py``).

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

# What a command's script does. The first six start a session and the next three end it (docs/arcade-architecture.md, Flows).
# "boot": starts the Gamer environment that all of an arcade's sessions share, if it is not already running, and waits until it answers. Every session queues one, so it is the first loading stage. "shutdown": stops that environment once no session of the arcade needs it. It belongs to the arcade and not to a session.
# "network": joins the Gamer environment to the user's own tailnet with Tailscale and reports the arcade's address there. The user approves an arcade once, and when this command is queued has not been decided.
# "apply": makes the running session use its changed controller, hotkeys or appearance configuration, on the arcade. "action": something the user asked a tool or the emulator to do during play, such as the recorder tool's "save_replay" or the emulator's "save_state".
CommandKind = Literal[
    "boot",
    "network",
    "mount",
    "cache",
    "configure",
    "stream",
    "launch",
    "stop",
    "flush",
    "unmount",
    "shutdown",
    "apply",
    "action",
]

# Where a command is in the queue.
# "queued": a command it depends on has not succeeded yet. "released": the Arcade Agent can claim it. "claimed": the agent has it and is running its script.
# "succeeded": the script exited with code 0 after printing a result marker. "failed": the script exited any other way. "cancelled": the agent killed the script because the server asked, or the server withdrew the command before the agent claimed it.
# "lost": the agent holds the command as claimed, but its script is gone and left no exit status, because the agent restarted during a boot or shutdown script or the Gamer environment restarted. The agent does not run it again, because a script such as launch is not safe to repeat.
# "refused": the agent did not start the script, because the command failed the agent's check of its signed envelope, or it was for the Gamer environment and the environment was not running.
# "expired": the command was released, and the agent did not claim it before the command's claim deadline, because the arcade was not reachable. The agent can no longer claim it.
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

# "starting": the start commands are running. "running": the launch script reported that the emulator is up. "stopping": the end commands are running.
# "ended": the save was finalized and the mount is gone. "failed": a command failed, and `error` on the session says which and why.
SessionStatus = Literal["starting", "running", "stopping", "ended", "failed"]


# --- Session Route ---

# GET /api/sessions/arcades


class ArcadeSummary(BaseModel):
    """One of the user's arcades, as Arcade Selection lists it."""

    arcade_id: str
    name: str
    # What the arcade's sessions run on, which releases are matched against. It is "linux" for an arcade that plays in the Gamer image, whatever its machine runs.
    os: HostOS
    arch: HostArch
    # The machine's own OS, which is what Arcade Selection shows, e.g. "macos" for a Mac that plays in the Gamer image.
    host_os: HostOS
    # `agent_version` is what the agent sent at enrolment or at its last claim call. `last_seen_at` is None until the agent has asked for work once. `last_seen_at` is the last time the agent asked for work, which can be long ago for an arcade that is online and has had nothing to do.
    agent_version: str | None = None
    last_seen_at: datetime | None = None
    # The agent is subscribed to the arcade's Redis channel right now, so a nudge would reach it.
    is_online: bool


# POST /api/sessions


class ToolSelection(BaseModel):
    """A tool the user turned on in Tools Selection."""

    tool_id: str
    version: str | None = None  # None: the tool's default_version
    options: dict[str, Any] = {}  # checked against the tool's options_schema


class SessionConfigurations(BaseModel):
    """The four kinds of configuration a session uses, each chosen on its own, so one hotkeys configuration serves every emulator and one appearance serves every emulator of a platform.

    Only the emulator configuration reaches the emulator, as config files. The other three are applied on the arcade, outside the emulator: the controller mapping and the hotkeys where input arrives on the host, and the appearance as a shader pass over the picture before it is encoded. So they work the same whichever client plays the stream: the web app's player, the Punktfunk client or Moonlight. The emulator's own controls are fixed by Gamer and the user cannot change them. That is why those three can change during play, and why every emulator gets the same options.

    Each field is the ID of a configuration of that kind from the Configurations Route. In a request, None means the user's default configuration of that kind. On a stored session, None means the user had no default, so nothing of that kind is applied: the emulator keeps its own settings, input passes through unmapped, there are no hotkeys, or there is no shader pass.

    Moving overlays, such as an FPS counter or an on-screen controller, are not here. They are tools.
    """

    # The emulator's own settings, such as "mgba-performance". It must be for the session's emulator, and it cannot change during play.
    emulator_configuration_id: str | None = None
    # Shortcuts such as save state, fast forward and exit.
    hotkeys_configuration_id: str | None = None
    # The controller mapping for the session's platform, such as "xbox-gba".
    controller_configuration_id: str | None = None
    # How the picture looks: shader effects, bezels and artwork, such as "gba-authentic".
    appearance_configuration_id: str | None = None


class StartSessionRequest(BaseModel):
    """What the Session Builder collected."""

    arcade_id: str
    game_ids: list[str] = Field(
        min_length=1
    )  # Library API game IDs of one playthrough, such as the discs of a multi-disc game; the first is the one launched. A second game with its own save is a separate session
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
    arcade_id: str
    game_ids: list[str]
    platform: str
    emulator_id: str
    emulator_version: str
    save_slot_id: str
    configurations: (
        SessionConfigurations  # what the session uses now, after any change during play
    )
    stages: list[
        SessionStage
    ]  # the start and end commands in the order they were queued; actions are listed by GET .../actions
    error: str | None = None  # set when status is "failed"
    started_at: datetime
    ended_at: datetime | None = None


# PATCH /api/sessions/{session_id}/configurations


class ChangeSessionConfigurationsRequest(BaseModel):
    """The configurations to change while the session plays. A field left out of the request is not changed. A field sent as null turns that kind off, for example no shader pass.

    The change is applied on the arcade by an "apply" command. The emulator configuration is not here, because an emulator reads its settings only when it starts.
    """

    hotkeys_configuration_id: str | None = None
    controller_configuration_id: str | None = None
    appearance_configuration_id: str | None = None


# POST /api/sessions/{session_id}/actions


class StartActionRequest(BaseModel):
    """Something for a tool or the emulator to do now, such as the recorder tool's "save_replay" with {"seconds": 30}."""

    tool_id: str | None = (
        None  # one of the session's tools; None: an action of the emulator itself, such as "save_state"
    )
    action: str  # the action's name, as the tool or the emulator lists it
    parameters: dict[str, Any] = {}  # checked against the action's parameters_schema


class SessionAction(BaseModel):
    """One action and how far it has got. An action is a command in the queue, so it has a command's status."""

    action_id: str
    tool_id: str | None = None  # None: an action of the emulator itself
    action: str
    parameters: dict[str, Any] = {}
    status: CommandStatus
    progress: dict[str, Any] | None = None  # the script's latest progress marker
    result: dict[str, Any] | None = (
        None  # the script's result marker, such as {"file": "clip-0001.mp4"}
    )
    started_at: datetime
    finished_at: datetime | None = None
