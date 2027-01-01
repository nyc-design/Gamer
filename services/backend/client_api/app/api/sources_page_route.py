"""Sources Page Route of the Client API: Serves the Sources Page and the Source Addition Modal. Each page or modal has one endpoint that loads what it shows, and the others are its actions.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException

from app.models.contracts.sources_page_contracts import (
    CreateSourceRequest,
    CreateSourceResponse,
    ListSourcesResponse,
    RefreshSourceResponse,
    SetSourceEnabledRequest,
    SetSourceEnabledResponse,
    UpdateSourceRequest,
    UpdateSourceResponse,
)

router = APIRouter(prefix="/api", tags=["sources-page-route"])


# STUB: list_sources
@router.get("/sources")
async def list_sources() -> ListSourcesResponse:
    """Stub for `GET /sources`.

    Sources Page: List game sources with their status
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_source
@router.post("/sources")
async def create_source(body: CreateSourceRequest) -> CreateSourceResponse:
    """Stub for `POST /sources`.

    Source Addition Modal: Add a game source that is a feed in a supported format, by its address
    Source Addition Modal: Add a game source that is a catalog file in a supported format, by uploading the file
    Source Addition Modal: Show that a feed or uploaded file is in no supported format, with the list of supported formats
    Source Addition Modal: Add a game source that is a single link or a torrent, by its address, magnet link or torrent file
    Source Addition Modal: Show how many entries the new source has, and how many are matched, need review or are unresolved
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_source
@router.patch("/sources/{source_id}")
async def update_source(
    source_id: str, body: UpdateSourceRequest
) -> UpdateSourceResponse:
    """Stub for `PATCH /sources/{source_id}`.

    Source Addition Modal: Change the name, address or catalog file of a game source, and show the entry counts again when the address or file changed
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: refresh_source
@router.post("/sources/{source_id}/refresh")
async def refresh_source(source_id: str) -> RefreshSourceResponse:
    """Stub for `POST /sources/{source_id}/refresh`.

    Sources Page: Refresh a game source
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: set_source_enabled
@router.put("/sources/{source_id}/enabled")
async def set_source_enabled(
    source_id: str, body: SetSourceEnabledRequest
) -> SetSourceEnabledResponse:
    """Stub for `PUT /sources/{source_id}/enabled`.

    Sources Page: Disable / enable a game source
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_source
@router.delete("/sources/{source_id}", status_code=204)
async def delete_source(source_id: str) -> None:
    """Stub for `DELETE /sources/{source_id}`.

    Sources Page: Delete a game source or catalog
    """
    raise HTTPException(status_code=501, detail="Not implemented")
