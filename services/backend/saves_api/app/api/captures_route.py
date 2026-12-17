"""Screenshots and clips persist independently of save finalization."""

from fastapi import APIRouter, HTTPException
from gamer_shared.contracts.saves_contracts import (
    CaptureSummary,
    CreateCaptureRequest,
    Download,
    UpdateCaptureRequest,
)
from gamer_shared.pagination import Page

from app.api import Limit, Offset, UserId

router = APIRouter(
    prefix="/api/captures",
    tags=["captures-route"],
    responses={501: {"description": "Not implemented"}},
)


# STUB: list_captures
@router.get("")
async def list_captures(
    user_id: UserId,
    slot_id: str | None = None,
    session_id: str | None = None,
    limit: Limit = 50,
    offset: Offset = 0,
) -> Page[CaptureSummary]:
    """Lists captures for `user_id`, optionally filtered by `slot_id` and `session_id`. Skip `offset` results and return up to `limit`."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_capture
@router.post("", status_code=201)
async def create_capture(user_id: UserId, body: CreateCaptureRequest) -> CaptureSummary:
    """Registers the screenshot or clip in `body` against a playthrough owned by `user_id`."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_capture
@router.get("/{capture_id}")
async def get_capture(user_id: UserId, capture_id: str) -> CaptureSummary:
    """Returns metadata for `capture_id` owned by `user_id`."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_capture
@router.patch("/{capture_id}")
async def update_capture(
    user_id: UserId, capture_id: str, body: UpdateCaptureRequest
) -> CaptureSummary:
    """Renames `capture_id` owned by `user_id` using the file name in `body`."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_capture
@router.delete("/{capture_id}", status_code=204)
async def delete_capture(user_id: UserId, capture_id: str) -> None:
    """Deletes `capture_id` for its owner `user_id` without changing save history."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: download_capture
@router.get("/{capture_id}/download")
async def download_capture(user_id: UserId, capture_id: str) -> Download:
    """Returns a temporary download for `capture_id` owned by `user_id`."""
    raise HTTPException(status_code=501, detail="Not implemented")
