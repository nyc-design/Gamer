"""Arcades, the sessions that play on them, and the command queue that drives a session.

Collections:
    arcades  Arcade
    enrollment_codes  EnrollmentCode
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
from gamer_shared.contracts.saves_contracts import FakeTime
from pydantic import BaseModel, Field

from app.models.database.shared_models import MongoDocument


class Arcade(MongoDocument):
    """A machine of the user's that runs the Arcade Agent and plays games.

    Whether the arcade is online is not stored. Redis is asked whether the agent is subscribed to the arcade's channel (`app/services/arcades/arcade_methods.py`).
    """

    user_id: str
    name: str
    # The OS and CPU that this arcade's sessions run on. A release's packages are matched against these two. An arcade that plays in the Gamer image has "linux" here whatever its machine runs, because the image is a Linux guest.
    os: HostOS
    arch: HostArch
    # The OS of the machine itself, where the Arcade Agent runs. A Mac that plays in the Gamer image has `os` "linux" and `host_os` "macos". It decides what starts the Gamer image on that machine, and it is what the user is shown. It equals `os` on a machine that plays without a guest. The machine's CPU needs no field of its own, because a guest runs on the machine's own CPU, which is `arch`.
    host_os: HostOS
    # SHA-256 of the credential that enrollment gave the agent, hex. The credential itself is not stored. Every Arcade Route call after enrollment is checked against it.
    credential_sha256: str
    # `agent_version` comes from enrollment and from every claim call. `last_seen_at` is None until the agent has asked for work once. It is the time of the agent's last claim call. It does not say whether the arcade is online, because an agent with nothing to do does not call.
    agent_version: str | None = None
    last_seen_at: datetime | None = None
    # How many gigabytes the arcade's package store may hold. The store keeps every downloaded file that has a hash and never changes (emulator packages, tool packages, game files and firmware files), so a later session does not download it again. The cache procedure removes the files that were used longest ago when the store grows past this size. None: the cache procedure's own default.
    cache_budget_gb: int | None = None


class EnrollmentCode(MongoDocument):
    """A one-time code that turns a machine into one of a user's arcades. `id` is the code itself, such as "K7M2-9QXD".

    The web app asks for one, the user types it into the Arcade Agent, and the agent sends it to the enroll endpoint. A code is used once and lasts `enrollment_code_ttl_seconds`.
    """

    user_id: str
    expires_at: datetime
    # Set by the enrollment that used the code. A code with a value here is refused.
    used_at: datetime | None = None


class SessionSave(BaseModel):
    """One save slot that a session holds checked out, with what the Saves API answered at the checkout."""

    slot_id: str
    # The slot's current version at the checkout, and the hash of that version's save. The session sends both back when the save is finalized, and the Saves API marks the new version as a branch when the slot's current version is by then another one. `base_hash` is None for a slot that is still empty, because its first version has no file.
    base_version_id: str
    base_hash: str | None = None
    # The stored file of the save at the checkout, which the WebDAV Route serves. None for a slot that is still empty.
    storage_file_id: str | None = None
    # The in-game clock the game resumes at. None when the slot does not keep a clock.
    fake_time: FakeTime | None = None
    # When the Saves API ends the checkout by itself unless it is renewed.
    checkout_expires_at: datetime | None = None
    # Where the emulator expects each file of the save, as Sigil gives it. The WebDAV Route serves the save's files at these paths in the session's tree.
    native_paths: list[str] = []


class Session(MongoDocument):
    """One play session on an arcade: what the user chose in the Session Builder, and how far the session has got.

    The session's start time is `created_at`. The session WebDAV tree is not stored. The WebDAV Route works it out from the choices here.

    Index: (user_id, status).
    """

    user_id: str
    arcade_id: str
    # Library API game IDs: the launch game first, then the request's other games, which may be on any platforms.
    game_ids: list[str]
    # The game that is launched, which the request named as its launch game. It is also the first of `game_ids`. `platform` is that game's platform.
    launched_game_id: str
    platform: str
    # A session has either an emulator or a runner. The emulator and the release that was chosen when the session started, when the session plays a game in an emulator.
    emulator_id: str | None = None
    emulator_version: str | None = None
    # The runner that the server chose for the launched game, when the session plays a PC game. `runner_version` is None for a runner that is part of the Gamer image.
    runner_id: str | None = None
    runner_version: str | None = None
    # The save slots this session holds checked out until its saves are finalized, at most one for each game.
    saves: list[SessionSave] = []
    tools: list[ToolSelection] = []
    # The request's choices with every omitted kind already replaced by Gamer's default at start, so changing a default later does not change this session. The hotkeys, controller and appearance choices can change during play.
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
    """One procedure for an Arcade Agent to run, with its values, in the command queue.

    The queue is the source of truth, and a Redis nudge only tells the agent to ask. The signed envelope is not stored. It is made at each claim, so that its expiry counts from the claim. `id` follows `UNIT_SAFE_ID_PATTERN`, as does a session's `id`, because the agent uses both in systemd unit names.

    A released command can have a claim deadline. A command that the agent has not claimed by then becomes "expired", so a session never waits without end for an arcade that went away (`app/services/sessions/command_methods.py`).

    Index: (arcade_id, status), (session_id, created_at).
    """

    arcade_id: str
    # None for a command that belongs to no session, such as "shutdown", which stops the environment that all of an arcade's sessions share.
    session_id: str | None = None
    kind: CommandKind
    # Set only when kind is "action".
    action: CommandAction | None = None
    # The values the script gets, as the procedure's parameters model writes them (`app/models/contracts/procedure_contracts.py`). They go into the signed envelope. A secret, such as the session's WebDAV token, is not stored here. It is made at the claim.
    parameters: dict[str, Any] = {}
    # IDs of the commands that must succeed before this one is released.
    depends_on: list[str] = []
    status: CommandStatus = "queued"
    # The server wants a claimed command's script killed. The agent learns of it from its next claim call.
    cancel_requested: bool = False
    # The highest marker `sequence` recorded for this command. A marker that arrives with a `sequence` not above it was already recorded and is ignored.
    last_marker_sequence: int = 0
    # The script's latest progress marker and its last result marker.
    progress: dict[str, Any] | None = None
    result: dict[str, Any] | None = None
    exit_code: int | None = None
    log_tail: str = ""
    # When the command stops being claimable, set at the moment the command becomes "released" by `claim_deadline_for`. None while the command is "queued", and None for a command that is still right to run however late the arcade claims it, such as "unmount".
    claim_deadline_at: datetime | None = None
    claimed_at: datetime | None = None
    finished_at: datetime | None = None
