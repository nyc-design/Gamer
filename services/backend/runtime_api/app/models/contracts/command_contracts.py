# runtime_api/app/models/contracts/command_contracts.py

"""What the Runtime Route takes and returns. The Runtime Agent on a runtime host is its only caller::

    POST /api/runtimes/{runtime_id}/commands/claim                  ClaimCommandsRequest -> ClaimCommandsResult
    POST /api/runtimes/{runtime_id}/commands/{command_id}/markers   ReportMarkersRequest -> 204
    POST /api/runtimes/{runtime_id}/commands/{command_id}/finished  ReportFinishedRequest -> 204

These contracts are kept in the Runtime API and not in the shared package, because the agent is written in Rust and no other Gamer API calls this route. The agent's own types follow the Runtime API's OpenAPI schema.
"""

from __future__ import annotations

from typing import Any, Literal

from gamer_shared.contracts.runtime_contracts import CommandKind
from pydantic import BaseModel, Field

# POST /api/runtimes/{runtime_id}/commands/claim

# Where an agent runs on its runtime's machine. "environment": inside the Gamer environment, where sessions play. "host": on the machine itself, where the environment is started and stopped.
AgentSide = Literal["host", "environment"]

# The command kinds that an agent on the "host" side takes. An agent on the "environment" side takes every other kind. "shutdown" is on the host side because an agent cannot report that its own environment has stopped.
HOST_SIDE_KINDS: frozenset[CommandKind] = frozenset({"boot", "shutdown"})


class ClaimCommandsRequest(BaseModel):
    """What the Runtime Agent says about itself each time it asks for work. The agent asks on a Redis nudge, on startup, after a reconnect and every 60 seconds, so this call is also how the server knows the runtime is online."""

    agent_version: str
    # The sides this agent takes commands for. The agent inside the Gamer environment sends ["environment"]. The same agent program on a Mac, a Windows PC or a Linux PC with Docker, outside the environment, sends ["host"]. On a machine that is itself the environment, such as a cloud VM, the one agent sends both.
    sides: list[AgentSide] = Field(min_length=1)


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
    """Everything the asking side of the runtime holds, not only what this call released, so an agent that lost a response or restarted gets its work back."""

    commands: list[
        SignedCommand
    ]  # every command of the asking sides in "claimed"; the agent starts the ones it is not running, or reports them as lost after a restart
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
