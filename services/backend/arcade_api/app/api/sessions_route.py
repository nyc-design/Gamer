"""Sessions Route of the Arcade API: Starts, lists, changes and stops sessions, and runs the actions of a session's emulator and tools. Each of them queues commands for the arcade.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.contracts.arcade_contracts.sessions_contracts import (
    CreateSessionActionRequest,
    CreateSessionActionResponse,
    CreateSessionRequest,
    CreateSessionResponse,
    GetSessionResponse,
    ListSessionActionsResponse,
    ListSessionsResponse,
    StopSessionResponse,
    UpdateSessionRequest,
    UpdateSessionResponse,
)

router = APIRouter(prefix="/api", tags=["sessions-route"])


# STUB: create_session
@router.post("/sessions")
async def create_session(body: CreateSessionRequest) -> CreateSessionResponse:
    """Stub for `POST /sessions`.

    Client API: Start session
    Client API: Start a session with one launch game and any number of other games, each with the save slot chosen for it or none
    Client API: Take the release chosen for each game of the session, and use the preferred or most recently added release of a game when the request names none
    Client API: Pick the runner of a PC launch game from the game sources each runner handles, without a choice by the user
    Client API: Refuse to start a session when the user does not have one of its games or the games are not all on one platform, by getting each game
    Client API: Give the arcade only the bindings of the hotkey profile whose action the session's emulator or tools offer, each with the trigger of that action
    Client API: Take the option values of each selected tool when a session starts
    Client API: Launch a PC game with the executable path stored on its release, and fail the launch with an error when the release has none or the file is not there after installation
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_sessions
@router.get("/sessions")
async def list_sessions() -> ListSessionsResponse:
    """Stub for `GET /sessions`.

    Client API: List the user's sessions
    Client API: Filter the user's sessions by active or past, and by arcade
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_session
@router.get("/sessions/{session_id}")
async def get_session(session_id: str) -> GetSessionResponse:
    """Stub for `GET /sessions/{session_id}`.

    Client API: Check session status, including recovering or removing a stale or failed session
    Client API: Show save version result upon session end
    Client API: Show Punktfunk connection details
    Client API: Show what the session runs: its games with the launch game marked, their save slots, the emulator and its release, the tools with their option values, and the configurations
    Client API: Show status of configuration change during session
    Client API: Show status of additions to session
    Client API: List the actions the session's emulator and tools offer, with the parameters of each
    Client API: List the bindings of the session's hotkey profile that work in the session, which are those whose action the session's emulator or tools offer
    Client API: Show the error and the end of the log when a command such as launch fails
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: stop_session
@router.post("/sessions/{session_id}/stop")
async def stop_session(session_id: str) -> StopSessionResponse:
    """Stub for `POST /sessions/{session_id}/stop`.

    Client API: End session
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_session
@router.patch("/sessions/{session_id}")
async def update_session(
    session_id: str, body: UpdateSessionRequest
) -> UpdateSessionResponse:
    """Stub for `PATCH /sessions/{session_id}`.

    Client API: Switch the controller mapping, hotkey profile or shader of a running session, through optional fields of the same request that adds games, save slots and tools
    Client API: Add a game, a save slot for a game that has none, or a tool to a running session, through add-only fields, so nothing is removed from a session
    Client API: Take the release chosen for an added game, and use the preferred or most recently added release when the request names none
    Client API: Return the commands a change queued, so that the status of each can be shown
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_session_action
@router.post("/sessions/{session_id}/actions")
async def create_session_action(
    session_id: str, body: CreateSessionActionRequest
) -> CreateSessionActionResponse:
    """Stub for `POST /sessions/{session_id}/actions`.

    Client API: Initiate action
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_session_actions
@router.get("/sessions/{session_id}/actions")
async def list_session_actions(session_id: str) -> ListSessionActionsResponse:
    """Stub for `GET /sessions/{session_id}/actions`.

    Client API: Show status of actions
    """
    raise HTTPException(status_code=501, detail="Not implemented")
