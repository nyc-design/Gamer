"""Agent Route of the Arcade API: The one route every Arcade Agent calls. An agent enrolls, claims its commands and reports their progress and result. The path names no arcade, because the agent's credential does.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.clients import NO_GENERATED_CLIENT

from app.models.contracts.agent_contracts import (
    ClaimAgentCommandsRequest,
    ClaimAgentCommandsResponse,
    CreateAgentCommandMarkerRequest,
    CreateAgentCommandMarkerResponse,
    EnrollAgentRequest,
    EnrollAgentResponse,
    FinishAgentCommandRequest,
    FinishAgentCommandResponse,
)

router = APIRouter(prefix="/api", tags=["agent-route"])


# STUB: enroll_agent
@router.post("/agent/enroll", openapi_extra=NO_GENERATED_CLIENT)
async def enroll_agent(body: EnrollAgentRequest) -> EnrollAgentResponse:
    """Stub for `POST /agent/enroll`.

    Arcade Agent: Enrollment code validation and registration info return
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: claim_agent_commands
@router.post("/agent/commands/claim", openapi_extra=NO_GENERATED_CLIENT)
async def claim_agent_commands(
    body: ClaimAgentCommandsRequest,
) -> ClaimAgentCommandsResponse:
    """Stub for `POST /agent/commands/claim`.

    Arcade Agent: Claim commands
    Arcade Agent: Get the launch command with the release's arguments and environment filled in for the session
    Arcade Agent: Get each selected tool's part of the start: a command before launch, arguments around the emulator, or a process alongside it
    Arcade Agent: Get the config files to place, with the release's action triggers and controller bindings written in
    Arcade Agent: Get an action to carry out: the release's trigger for a shipped emulator action, and otherwise the action's key press with its target window or its command
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_agent_command_marker
@router.post("/agent/commands/{command_id}/markers", openapi_extra=NO_GENERATED_CLIENT)
async def create_agent_command_marker(
    command_id: str, body: CreateAgentCommandMarkerRequest
) -> CreateAgentCommandMarkerResponse:
    """Stub for `POST /agent/commands/{command_id}/markers`.

    Arcade Agent: Report commands progress and results
    Arcade Agent: Report tailnet address
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: finish_agent_command
@router.post("/agent/commands/{command_id}/finished", openapi_extra=NO_GENERATED_CLIENT)
async def finish_agent_command(
    command_id: str, body: FinishAgentCommandRequest
) -> FinishAgentCommandResponse:
    """Stub for `POST /agent/commands/{command_id}/finished`.

    Arcade Agent: Report that a command finished
    """
    raise HTTPException(status_code=501, detail="Not implemented")
