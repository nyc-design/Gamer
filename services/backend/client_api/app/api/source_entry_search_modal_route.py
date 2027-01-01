"""Source Entry Search Modal Route of the Client API: Serves the Source Entry Search Modal: the first endpoint loads what it shows, and the others are its actions.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException

from app.models.contracts.source_entry_search_modal_contracts import (
    ListSourceEntriesResponse,
    ListSourceEntryGameOptionsResponse,
    SetSourceEntryMatchRequest,
    SetSourceEntryMatchResponse,
)

router = APIRouter(prefix="/api", tags=["source-entry-search-modal-route"])


# STUB: list_source_entries
@router.get("/source-entries")
async def list_source_entries() -> ListSourceEntriesResponse:
    """Stub for `GET /source-entries`.

    Source Entry Search Modal: Search the entries of all game sources and catalogs
    Source Entry Search Modal: Search the entries of one game source, when the modal is opened from that source
    Source Entry Search Modal: Filter entries by match status, such as needs review or unresolved
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_source_entry_game_options
@router.get("/source-entries/game-options")
async def list_source_entry_game_options() -> ListSourceEntryGameOptionsResponse:
    """Stub for `GET /source-entries/game-options`.

    Source Entry Search Modal: Show live game search results while the user types the game an entry belongs to
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: set_source_entry_match
@router.put("/source-entries/{entry_id}/match")
async def set_source_entry_match(
    entry_id: str, body: SetSourceEntryMatchRequest
) -> SetSourceEntryMatchResponse:
    """Stub for `PUT /source-entries/{entry_id}/match`.

    Source Entry Search Modal: Correct the game or content type matched to a source entry
    Source Entry Search Modal: Confirm that a match that needs review is right, without opening the correction sheet
    Source Entry Search Modal: Match an entry to the game the modal was opened from in one tap
    """
    raise HTTPException(status_code=501, detail="Not implemented")
