"""Sources Route of the Games API: The places games come from. A source is a feed, a catalog file, a link or a torrent, and its entries are the things it offers, each matched to a game.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.contracts.games_contracts.sources_contracts import (
    CreateSourceRequest,
    CreateSourceResponse,
    ListSourceEntriesResponse,
    ListSourcesResponse,
    RefreshSourceResponse,
    UpdateSourceEntryRequest,
    UpdateSourceEntryResponse,
    UpdateSourceRequest,
    UpdateSourceResponse,
)

router = APIRouter(prefix="/api", tags=["sources-route"])


# STUB: create_source
@router.post("/sources")
async def create_source(body: CreateSourceRequest) -> CreateSourceResponse:
    """Stub for `POST /sources`.

    Client API: Add game source from a feed or an uploaded catalog file in a supported format, a link or a torrent
    Client API: Recognise the format of a feed or uploaded file from its content, and reject one in no supported format with the list of supported formats
    Client API: Report how many entries a new source has, and how many are matched, need review or are unresolved
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_sources
@router.get("/sources")
async def list_sources() -> ListSourcesResponse:
    """Stub for `GET /sources`.

    Client API: List game sources with their status
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_source_entries
@router.get("/sources/entries")
async def list_source_entries() -> ListSourceEntriesResponse:
    """Stub for `GET /sources/entries`.

    Client API: Search the entries of all game sources
    Client API: Search the entries of one game source
    Client API: Filter source entries by match status
    Client API: List available sources for a game
    Client API: List available sources for an update or a DLC of a game
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_source_entry
@router.patch("/sources/entries/{entry_id}")
async def update_source_entry(
    entry_id: str, body: UpdateSourceEntryRequest
) -> UpdateSourceEntryResponse:
    """Stub for `PATCH /sources/entries/{entry_id}`.

    Client API: Correct the game or content type matched to a source entry
    Client API: Confirm that a match that needs review is right, so a refresh does not change it
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_source
@router.patch("/sources/{source_id}")
async def update_source(
    source_id: str, body: UpdateSourceRequest
) -> UpdateSourceResponse:
    """Stub for `PATCH /sources/{source_id}`.

    Client API: Disable / enable a game source
    Client API: Change the name, address or catalog file of a game source, and read its entries again when the address or file changed
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: refresh_source
@router.post("/sources/{source_id}/refresh")
async def refresh_source(source_id: str) -> RefreshSourceResponse:
    """Stub for `POST /sources/{source_id}/refresh`.

    Client API: Refresh a game source
    Client API: Mark an entry as needing review when its game came from a weak title comparison or its content type was guessed from its name
    Client API: Index an entry that the format gives no file list for as an unlisted pack, with its links and without files
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_source
@router.delete("/sources/{source_id}", status_code=204)
async def delete_source(source_id: str) -> None:
    """Stub for `DELETE /sources/{source_id}`.

    Client API: Delete game source catalogs
    """
    raise HTTPException(status_code=501, detail="Not implemented")
