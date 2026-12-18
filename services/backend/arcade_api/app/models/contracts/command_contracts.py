# arcade_api/app/models/contracts/command_contracts.py

"""What the Arcade Route takes and returns. The Arcade Agent on an arcade is its only caller::

    POST /api/arcades/enroll                                       EnrollArcadeRequest -> EnrollArcadeResult
    POST /api/arcades/{arcade_id}/commands/claim                  ClaimCommandsRequest -> ClaimCommandsResult
    POST /api/arcades/{arcade_id}/commands/{command_id}/markers   ReportMarkersRequest -> 204
    POST /api/arcades/{arcade_id}/commands/{command_id}/finished  ReportFinishedRequest -> 204

These models follow version 1 of the arcade contract, which is written in the Gamer-Arcade repository (`nyc-design/Gamer-Arcade`, `contract/README.md`) and is what the Rust agent implements. Change one only together with the other.

They are kept in the Arcade API and not in the shared package, because the agent is written in Rust and no other Gamer API calls this route.

Every call except enrollment carries `Authorization: Bearer <credential>`, the credential that enrollment returned. The answer 401 tells the agent that the user revoked the arcade, and the agent then stops asking.

What a procedure's `parameters` and result hold is in `procedure_contracts.py`.
"""

from __future__ import annotations

from typing import Any, Literal

from gamer_shared.contracts.arcade_contracts import CommandKind, HostArch, HostOS
from pydantic import BaseModel, Field

# A command ID and a session ID may hold only letters, digits, "-" and "_", and at most 64 characters, because the agent uses them in systemd unit names (`gamer-<command_id>.service`, `gamer-<session_id>.slice`). The agent refuses a command whose ID breaks the rule.
UNIT_SAFE_ID_PATTERN = r"^[A-Za-z0-9_-]{1,64}$"

# The longest `log_tail` the agent sends, in characters.
LOG_TAIL_MAX_CHARACTERS = 4000

# POST /api/arcades/enroll


class EnrollArcadeRequest(BaseModel):
    """What a newly installed Arcade Agent sends to turn its machine into an arcade. The user gets the one-time code from the web app and types it into the agent."""

    # The one-time code, such as "K7M2-9QXD".
    code: str
    # The name the user gave the machine, such as "Living room PC".
    name: str
    # The OS and CPU of the machine the agent runs on, such as "windows" and "x86_64". This is the machine itself, not what its sessions run on.
    os: HostOS
    arch: HostArch
    agent_version: str


class EnrollArcadeResult(BaseModel):
    """What the agent stores in its state folder and uses for every later call. The answer is 403 instead when the code is unknown, used or expired."""

    arcade_id: str
    # An opaque secret that the agent sends as `Authorization: Bearer <credential>`. It is returned only here.
    credential: str
    # Where the agent subscribes for nudges, with `SUBSCRIBE` to exactly `redis_channel`, such as "arcade:a1". The content of a message is ignored.
    redis_url: str
    redis_channel: str


# POST /api/arcades/{arcade_id}/commands/claim

# Where the agent runs a command's script. "host": on the machine itself, as a plain process. "environment": inside the Gamer environment, as the systemd unit `gamer-<command_id>.service`, so the script does not depend on the agent's connection to the environment. The agent reports a command for the environment as "refused" when the environment is not running.
RunsOn = Literal["host", "environment"]

# The command kinds whose scripts run on the host, because they start and stop the Gamer environment. Every other kind runs inside the environment. The agent does not know this rule. It reads `runs_on` on each command.
HOST_KINDS: frozenset[CommandKind] = frozenset({"boot", "shutdown"})


class ClaimCommandsRequest(BaseModel):
    """What the Arcade Agent says about itself each time it asks for work. The agent asks at four moments and never on a timer: when it starts, each time its Redis subscription is established, when a message arrives on its Redis channel, and after it has reported a command as finished. This call is not how the server knows the arcade is online: the agent's Redis subscription is."""

    agent_version: str


class CommandEnvelope(BaseModel):
    """The signed part of a command. The server writes it as one JSON text, signs the UTF-8 bytes of that text, and sends the text as the string `SignedCommand.envelope`. The agent verifies the signature over the string's bytes before it parses them, so no rule about key order or spacing is needed.

    The agent refuses a command, and reports it as finished with the reason "refused", when `arcade_id` is another arcade, the script does not hash to `script_sha256`, an ID breaks the character rule, or `expires_at` has passed.
    """

    command_id: str = Field(pattern=UNIT_SAFE_ID_PATTERN)
    # Must equal the agent's own arcade.
    arcade_id: str
    # The session the command belongs to, or None. The script gets it as GAMER_SESSION_ID.
    session_id: str | None = Field(default=None, pattern=UNIT_SAFE_ID_PATTERN)
    # The agent only logs it.
    kind: CommandKind
    # The signature covers it, so a script written for the environment cannot be made to run on the host.
    runs_on: RunsOn
    # The name of the procedure script, which is the command's kind, such as "mount". The agent only logs it. `script_sha256` says exactly which text the script has.
    procedure: str
    # Hex SHA-256 of the UTF-8 bytes of `SignedCommand.script`.
    script_sha256: str
    # The values for the script, which reads them from the file named by GAMER_PARAMETERS. `procedure_contracts.py` has one model per procedure.
    parameters: dict[str, Any] = {}
    # Unix seconds. The agent may start the script until `expires_at`. A script that is already running is not affected.
    issued_at: int
    expires_at: int


class SignedCommand(BaseModel):
    """One command the Arcade Agent holds. A command is a fixed, tested procedure script plus its values as signed JSON. The values are never written into the script text. The agent runs the script without knowing what it does, and forwards the marker lines it prints."""

    # The JSON text of a `CommandEnvelope`, exactly as it was signed.
    envelope: str
    # Base64 Ed25519 signature of the UTF-8 bytes of `envelope`.
    signature: str
    # Names the public key to verify with, such as "gamer-1". The agent has its public keys built in, by `key_id`, and refuses an unknown one.
    key_id: str
    # The whole Python file of the procedure, run with `uv run --script`.
    script: str
    # Values the script needs that must not be logged, such as {"webdav_token": "…"} for a mount command. They are outside the envelope and unsigned. The script reads them from the file named by GAMER_SECRETS, and the agent never writes them to its journal or a log.
    secrets: dict[str, str] = {}


class ClaimCommandsResult(BaseModel):
    """Everything the arcade holds, not only what this call released, so an agent that lost a response or restarted gets its work back."""

    # Every command in "claimed". The agent starts the ones it has not seen, goes on following the ones it is running, and reports as lost the ones it has no trace of having finished.
    commands: list[SignedCommand]
    # Claimed commands whose scripts the agent must stop and report as cancelled.
    cancel_command_ids: list[str] = []


# POST /api/arcades/{arcade_id}/commands/{command_id}/markers


class Marker(BaseModel):
    """One marker line a script printed, `::<kind>:: <json object>` (docs/arcade-architecture.md, Script contract)."""

    # Counts the command's markers from 1 in the order the script printed them. The agent may send a marker again after a restart, and the server ignores a `sequence` it already has.
    sequence: int = Field(ge=1)
    kind: Literal["progress", "result"]
    # The line's JSON, such as {"stage": "caching", "percent": 40}.
    data: dict[str, Any]


class ReportMarkersRequest(BaseModel):
    """Markers in the order the script printed them. The agent may send one per call or several that appeared together."""

    markers: list[Marker] = Field(min_length=1)


# POST /api/arcades/{arcade_id}/commands/{command_id}/finished


class ReportFinishedRequest(BaseModel):
    """What the Arcade Agent knows about a script that is no longer running, or that it never started. The script's own outcome is its last `result` marker, which was sent before this.

    The answer 404 means the arcade does not hold the command as claimed, and the agent then forgets the command. On any other failure the agent keeps the report on disk and sends it again at its next claim call.
    """

    # "exited": the script ended by itself. "cancelled": the agent stopped it on the server's request. "lost": the script is gone and left no result, because the agent restarted during a host command or the Gamer environment restarted. "refused": the agent did not start the script, because the command failed a check of the envelope or the environment is not running; `log_tail` says which.
    reason: Literal["exited", "cancelled", "lost", "refused"]
    # None unless the reason is "exited".
    exit_code: int | None = None
    # The end of the script's output, for the error shown to the user.
    log_tail: str = Field(default="", max_length=LOG_TAIL_MAX_CHARACTERS)
