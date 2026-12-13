# arcade_api/app/models/contracts/command_contracts.py

"""What the Arcade Route takes and returns. The Arcade Agent on an arcade is its only caller::

    POST /api/arcades/{arcade_id}/commands/claim                  ClaimCommandsRequest -> ClaimCommandsResult
    POST /api/arcades/{arcade_id}/commands/{command_id}/markers   ReportMarkersRequest -> 204
    POST /api/arcades/{arcade_id}/commands/{command_id}/finished  ReportFinishedRequest -> 204

These contracts are kept in the Arcade API and not in the shared package, because the agent is written in Rust and no other Gamer API calls this route. The agent's own types follow the Arcade API's OpenAPI schema.
"""

from __future__ import annotations

from typing import Any, Literal

from gamer_shared.contracts.arcade_contracts import CommandKind
from pydantic import BaseModel, Field

# POST /api/arcades/{arcade_id}/commands/claim

# Where the agent runs a command's script. "host": on the machine itself, as a plain process. "environment": inside the Gamer environment, as a systemd unit named after the command, so the script does not depend on the agent's connection to the environment. On a machine that is itself the environment, both are the same machine and only the way of running differs.
RunsOn = Literal["host", "environment"]

# The command kinds whose scripts run on the host, because they start and stop the Gamer environment. Every other kind runs inside the environment. The agent does not know this rule. It reads `runs_on` on each command.
HOST_KINDS: frozenset[CommandKind] = frozenset({"boot", "shutdown"})


class ClaimCommandsRequest(BaseModel):
    """What the Arcade Agent says about itself each time it asks for work. The agent asks when it starts, each time its Redis subscription is established again, and on a Redis nudge. It does not ask on a timer, and this call is not how the server knows the arcade is online: the agent's Redis subscription is."""

    agent_version: str


class SignedCommand(BaseModel):
    """One command the Arcade Agent holds, with the signature the agent must verify before running the script. The agent runs the script without knowing what it does, and forwards the marker lines it prints.

    The signed message is the UTF-8 text of `command_id`, `arcade_id` (from the URL), `runs_on`, `script_sha256` and `expires_at`, in that order, joined by a newline. For example "c1\\nr1\\nenvironment\\n9f86d0…\\n1797076800". The agent refuses a command whose signature fails, whose script does not hash to `script_sha256`, or whose `expires_at` has passed.
    """

    command_id: str
    session_id: str | None = (
        None  # the agent passes it to the script as GAMER_SESSION_ID
    )
    kind: CommandKind
    # Where the agent runs the script. The signature covers it, so a script written for the environment cannot be made to run on the host.
    runs_on: RunsOn
    script: str  # the whole Python file, run with `uv run --script`; this command's values are written into it, so the signature covers them
    script_sha256: str  # hex
    expires_at: int  # Unix seconds; the agent may start the script until then, and a script already running is not affected
    signature: str  # Ed25519, base64


class ClaimCommandsResult(BaseModel):
    """Everything the arcade holds, not only what this call released, so an agent that lost a response or restarted gets its work back."""

    commands: list[
        SignedCommand
    ]  # every command in "claimed"; the agent starts the ones it has not started, goes on following the ones whose scripts still run, and reports as lost the ones whose scripts are gone without an exit status
    cancel_command_ids: list[
        str
    ] = []  # claimed commands whose scripts the agent must kill and report as cancelled


# POST /api/arcades/{arcade_id}/commands/{command_id}/markers


class Marker(BaseModel):
    """One marker line a script printed, `::<kind>:: <json>` (docs/arcade-architecture.md, Script contract)."""

    kind: Literal["progress", "result"]
    data: dict[str, Any]  # the line's JSON, such as {"stage": "caching", "percent": 40}


class ReportMarkersRequest(BaseModel):
    """Markers in the order the script printed them. The agent may send one per call or several that appeared together."""

    markers: list[Marker] = Field(min_length=1)


# POST /api/arcades/{arcade_id}/commands/{command_id}/finished


class ReportFinishedRequest(BaseModel):
    """What the Arcade Agent knows about a script that is no longer running. The script's own outcome is its last `result` marker, which was sent before this."""

    # "exited": the script ended by itself. "cancelled": the agent killed it on the server's request. "lost": the script is gone and left no exit status, because the agent restarted during a host command or the Gamer environment restarted.
    reason: Literal["exited", "cancelled", "lost"]
    exit_code: int | None = None  # None unless the reason is "exited"
    log_tail: str = (
        ""  # the end of the script's output, for the error shown to the user
    )
