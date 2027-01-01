"""Game Search Page Route of the Client API: Serves the Game Search Page: the first endpoint loads what it shows, and the others are its actions.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException

from app.models.contracts.game_search_page_contracts import (
    SearchGamesResponse,
)

router = APIRouter(prefix="/api", tags=["game-search-page-route"])


# STUB: search_games
@router.get("/search")
async def search_games() -> SearchGamesResponse:
    """Stub for `GET /search`.

    Game Search Page: Game search
    Game Search Page: Mark each search result that is already in the library
    """
    raise HTTPException(status_code=501, detail="Not implemented")
