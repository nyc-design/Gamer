"""Games Route of the Games API: The game catalog: search by title and the details of one game, both filled from the metadata providers.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.contracts.games_contracts.games_contracts import (
    GetGameResponse,
    ListGamesResponse,
)

router = APIRouter(prefix="/api", tags=["games-route"])


# STUB: list_games
@router.get("/games")
async def list_games() -> ListGamesResponse:
    """Stub for `GET /games`.

    Client API: Game search
    Client API: Game search as the user types, for picking the game a source entry belongs to
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_game
@router.get("/games/{game_id}")
async def get_game(game_id: str) -> GetGameResponse:
    """Stub for `GET /games/{game_id}`.

    Client API: Game metadata
    """
    raise HTTPException(status_code=501, detail="Not implemented")
