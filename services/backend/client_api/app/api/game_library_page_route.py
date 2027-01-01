"""Game Library Page Route of the Client API: Serves the Game Library Page: the first endpoint loads what it shows, and the others are its actions.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException

from app.models.contracts.game_library_page_contracts import (
    GetLibraryResponse,
)

router = APIRouter(prefix="/api", tags=["game-library-page-route"])


# STUB: get_library
@router.get("/library")
async def get_library() -> GetLibraryResponse:
    """Stub for `GET /library`.

    Game Library Page: Games lists + search
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_library_game
@router.delete("/library/{game_id}", status_code=204)
async def delete_library_game(game_id: str) -> None:
    """Stub for `DELETE /library/{game_id}`.

    Game Library Page: Game deletions
    """
    raise HTTPException(status_code=501, detail="Not implemented")
