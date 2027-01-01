"""Session Management Page Route of the Client API: Serves the Session Management Page, the Session Addition Modal and the Session Configuration Modal. Each page or modal has one endpoint that loads what it shows, and the others are its actions.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException

from app.models.contracts.session_management_page_contracts import (
    CreateSessionActionRequest,
    CreateSessionActionResponse,
    GetSessionChoicesResponse,
    GetSessionResponse,
    ListSessionGamesResponse,
    StopSessionResponse,
    UpdateSessionRequest,
    UpdateSessionResponse,
)

router = APIRouter(prefix="/api", tags=["session-management-page-route"])


# STUB: get_session
@router.get("/sessions/{session_id}")
async def get_session(session_id: str) -> GetSessionResponse:
    """Stub for `GET /sessions/{session_id}`.

    Session Management Page: Show session status
    Session Management Page: Show the games of the session, with the launch game marked
    Session Management Page: Show the save slot of each game in the session and its latest version
    Session Management Page: Show the emulator, its release and the tools of the session, with the option values of each tool
    Session Management Page: Show the emulator configuration, controller mapping, hotkey profile and shader of the session
    Session Management Page: Show status of configuration change
    Session Management Page: Show status of additions to session
    Session Management Page: List the actions the session's emulator and tools offer, with the parameters of each
    Session Management Page: Show status of actions
    Session Management Page: List the bindings of the session's hotkey profile that work in this session
    Session Management Page: Show the error and the end of the log when a command such as launch fails
    Session Management Page: Show Punktfunk connection details
    Session Management Page: Show save slot result, which is the new version and its branch
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_session_choices
@router.get("/sessions/{session_id}/choices")
async def get_session_choices(session_id: str) -> GetSessionChoicesResponse:
    """Stub for `GET /sessions/{session_id}/choices`.

    Session Addition Modal: List the releases of the chosen game that are ready, to choose one, with the preferred release chosen first, or the most recently added release when the game has no preferred one
    Session Addition Modal: List the save slots of a game of the session, to choose one, a new one or none
    Session Addition Modal: List the tools that work with the session's emulator, with the options of each
    Session Configuration Modal: List the controller mappings, hotkey profiles and shaders the session can switch to
    Session Configuration Modal: Show how many bindings of each hotkey profile work in this session
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_session_games
@router.get("/sessions/{session_id}/games")
async def list_session_games(session_id: str) -> ListSessionGamesResponse:
    """Stub for `GET /sessions/{session_id}/games`.

    Session Addition Modal: Search the library as the user types, for a game to add to the running session
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_session
@router.patch("/sessions/{session_id}")
async def update_session(
    session_id: str, body: UpdateSessionRequest
) -> UpdateSessionResponse:
    """Stub for `PATCH /sessions/{session_id}`.

    Session Addition Modal: Add a game to the running session, with the release chosen for it and a save slot or none
    Session Addition Modal: Give a save slot to a game of the session that has none
    Session Addition Modal: Add a tool to the running session, with its option values
    Session Configuration Modal: Change controls, hotkeys, or shaders during session
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_session_action
@router.post("/sessions/{session_id}/actions")
async def create_session_action(
    session_id: str, body: CreateSessionActionRequest
) -> CreateSessionActionResponse:
    """Stub for `POST /sessions/{session_id}/actions`.

    Session Management Page: Initiate action
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: stop_session
@router.post("/sessions/{session_id}/stop")
async def stop_session(session_id: str) -> StopSessionResponse:
    """Stub for `POST /sessions/{session_id}/stop`.

    Session Management Page: End session
    """
    raise HTTPException(status_code=501, detail="Not implemented")
