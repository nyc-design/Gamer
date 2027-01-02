"""Captures Route of the Saves API: Screenshots and video clips of play. A capture belongs to a save slot and is kept whether or not its session added a save version.

Every endpoint is a stub that answers 501 and has no auth dependency yet. `create_capture` is one multipart request, with its request model as JSON in the form field `request` and the capture as `file`.
"""

from typing import Annotated

from fastapi import APIRouter, HTTPException, UploadFile
from gamer_shared.contracts.saves_contracts.captures_contracts import (
    CreateCaptureRequest,
    CreateCaptureResponse,
    ListCapturesResponse,
    ResolveCaptureResponse,
    UpdateCaptureRequest,
    UpdateCaptureResponse,
)
from gamer_shared.http.files import JsonPart
from gamer_shared.pagination import PageQuery

router = APIRouter(prefix="/api/captures", tags=["captures-route"])


# STUB: list_captures
@router.get("")
async def list_captures(
    page: PageQuery, game_id: str | None = None, slot_id: str | None = None
) -> ListCapturesResponse:
    """Stub for `GET /captures`.

    Client API: List captures for a game / save slot
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_capture
@router.post("")
async def create_capture(
    body: Annotated[CreateCaptureRequest, JsonPart(CreateCaptureRequest)],
    file: UploadFile,
) -> CreateCaptureResponse:
    """Stub for `POST /captures`.

    Arcade API: Add a capture for the session's save slot
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: resolve_capture
@router.get("/{capture_id}/resolve")
async def resolve_capture(capture_id: str) -> ResolveCaptureResponse:
    """Stub for `GET /captures/{capture_id}/resolve`.

    Client API: View / download a capture
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_capture
@router.patch("/{capture_id}")
async def update_capture(
    capture_id: str, body: UpdateCaptureRequest
) -> UpdateCaptureResponse:
    """Stub for `PATCH /captures/{capture_id}`.

    Client API: Rename a capture or change its caption
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_capture
@router.delete("/{capture_id}", status_code=204)
async def delete_capture(capture_id: str) -> None:
    """Stub for `DELETE /captures/{capture_id}`.

    Client API: Delete a capture
    """
    raise HTTPException(status_code=501, detail="Not implemented")
