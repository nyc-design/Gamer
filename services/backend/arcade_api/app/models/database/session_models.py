"""Arcades, the sessions that play on them, and the command queue that drives a session.

Collections:
    arcades  Arcade
    sessions  Session
    commands  Command
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from gamer_shared.contracts.arcade_contracts import (
    CommandKind,
    CommandStatus,
    HostArch,
    HostOS,
    SessionConfigurations,
    SessionStatus,
    ToolSelection,
)
from pydantic import BaseModel, Field

from app.models.database.shared_models import MongoDocument


class Arcade(MongoDocument):
    """A machine of the user's that runs the Arcade Agent and plays games.

    Whether the arcade is online is not stored. Redis is asked whether the agent is subscribed to the arcade's channel (`app/services/arcades/arcade_status.py`).
    """

    user_id: str
    name: str
    # The OS and CPU that this arcade's sessions run on. A release's packages are matched against these two. An arcade that plays in the Gamer image has "linux" here whatever its machine runs, because the image is a Linux guest.
    os: HostOS
    arch: HostArch
    # The OS of the machine itself, where the Arcade Agent runs. A Mac that plays in the Gamer image has `os` "linux" and `host_os` "macos". It decides what starts the Gamer image on that machine, and it is what the user is shown. It equals `os` on a machine that plays without a guest. The machine's CPU needs no field of its own, because a guest runs on the machine's own CPU, which is `arch`.
    host_os: HostOS
    # Both are None until the agent has asked for work once. `last_seen_at` is the time of the agent's last claim call. It does not say whether the arcade is online, because an agent with nothing to do does not call.
    agent_version: str | None = None
    last_seen_at: datetime | None = None


class Session(MongoDocument):
    """One play session on an arcade: what the user chose in the Session Builder, and how far the session has got.

    The session's start time is `created_at`. The session WebDAV tree is not stored. The WebDAV Route works it out from the choices here.

    Index: (user_id, status).
    """

    user_id: str
    arcade_id: str
    # Library API game IDs. The first is the game launched.
    game_ids: list[str]
    platform: str
    emulator_id: str
    # The release that was chosen when the session started, never None.
    emulator_version: str
    # The Saves API slot this session holds checked out until its save is finalized.
    save_slot_id: str
    tools: list[ToolSelection] = []
    # The request's choices with every omitted kind already replaced by the user's default at start, so changing a default later does not change this session. The hotkeys, controller and appearance choices can change during play.
    configurations: SessionConfigurations = Field(default_factory=SessionConfigurations)
    status: SessionStatus = "starting"
    # Which command failed and the end of its log, when status is "failed".
    error: str | None = None
    ended_at: datetime | None = None


class CommandAction(BaseModel):
    """What the user asked for, on a command of kind "action"."""

    # None for an action of the emulator itself.
    tool_id: str | None = None
    name: str
    parameters: dict[str, Any] = {}


class Command(MongoDocument):
    """One signed script for an Arcade Agent to run, in the command queue.

    The queue is the source of truth, and a Redis nudge only tells the agent to ask. The signature is not stored. It is made at each claim, so that its expiry counts from the claim.

    A released command can have a claim deadline. A command that the agent has not claimed by then becomes "expired", so a session never waits without end for an arcade that went away (`app/services/sessions/command_deadlines.py`).

    Index: (arcade_id, status), (session_id, created_at).
    """

    arcade_id: str
    # None for a command that belongs to no session, such as "shutdown", which stops the environment that all of an arcade's sessions share.
    session_id: str | None = None
    kind: CommandKind
    # Set only when kind is "action".
    action: CommandAction | None = None
    # The whole Python file. The values this command needs, such as paths and the launch arguments, are written into it, so the signature covers them.
    script: str
    # IDs of the commands that must succeed before this one is released.
    depends_on: list[str] = []
    status: CommandStatus = "queued"
    # The server wants a claimed command's script killed. The agent learns of it from its next claim call.
    cancel_requested: bool = False
    # The script's latest progress marker and its last result marker.
    progress: dict[str, Any] | None = None
    result: dict[str, Any] | None = None
    exit_code: int | None = None
    log_tail: str = ""
    # When the command stops being claimable, set at the moment the command becomes "released" by `claim_deadline_for`. None while the command is "queued", and None for a command that is still right to run however late the arcade claims it, such as "unmount".
    claim_deadline_at: datetime | None = None
    claimed_at: datetime | None = None
    finished_at: datetime | None = None
