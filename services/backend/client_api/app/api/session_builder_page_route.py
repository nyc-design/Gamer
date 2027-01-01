"""Session Builder Page Route of the Client API: Serves the Session Builder Page: the first endpoint loads what it shows, and the others are its actions.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException

from app.models.contracts.session_builder_page_contracts import (
    GetSessionBuilderChoicesResponse,
    GetSessionBuilderResponse,
    ListSessionBuilderGamesResponse,
    StartSessionRequest,
    StartSessionResponse,
)

router = APIRouter(prefix="/api", tags=["session-builder-page-route"])


# STUB: get_session_builder
@router.get("/session-builder")
async def get_session_builder() -> GetSessionBuilderResponse:
    """Stub for `GET /session-builder`.

    Session Builder Page: Show list of available arcades
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_session_builder_games
@router.get("/session-builder/games")
async def list_session_builder_games() -> ListSessionBuilderGamesResponse:
    """Stub for `GET /session-builder/games`.

    Session Builder Page: Search the library as the user types, to add a game to the session
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_session_builder_choices
@router.get("/session-builder/choices")
async def get_session_builder_choices() -> GetSessionBuilderChoicesResponse:
    """Stub for `GET /session-builder/choices`.

    Session Builder Page: List the releases of each added game that are ready, to choose one per game, with the preferred release chosen first, or the most recently added release when the game has no preferred one
    Session Builder Page: List the save slots of each added game, to choose one or none per game
    Session Builder Page: Emulators, arcades, tools, and configurations
    Session Builder Page: List the shipped shaders and the user's shader presets, to choose one or no shader
    Session Builder Page: Show missing firmware for the selected emulator
    Session Builder Page: Show the options of each selected tool, with their defaults
    Session Builder Page: Show how many bindings of the chosen hotkey profile work with the chosen emulator and tools
    Session Builder Page: Warn about each setting of the chosen emulator configuration that the chosen emulator release does not have
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: start_session
@router.post("/session-builder/start")
async def start_session(body: StartSessionRequest) -> StartSessionResponse:
    """Stub for `POST /session-builder/start`.

    Session Builder Page: Session start
    Session Builder Page: Mark one added game as the launch game, which is the game the emulator starts
    Session Builder Page: Start each game with the release chosen for it
    Session Builder Page: Require a save slot, existing or new, for the launch game only
    """
    raise HTTPException(status_code=501, detail="Not implemented")
