"""Captures Route of the Saves API: Screenshots and video clips of play. A capture belongs to a save slot and is kept whether or not its session added a save version.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.contracts.saves_contracts.captures_contracts import (
    CreateCaptureRequest,
    CreateCaptureResponse,
    ListCapturesResponse,
    ResolveCaptureResponse,
    UpdateCaptureRequest,
    UpdateCaptureResponse,
)

router = APIRouter(prefix="/api", tags=["captures-route"])


# STUB: list_captures
@router.get("/captures")
async def list_captures() -> ListCapturesResponse:
    """Stub for `GET /captures`.

    Client API: List captures for a game / save slot
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_capture
@router.post("/captures")
async def create_capture(body: CreateCaptureRequest) -> CreateCaptureResponse:
    """Stub for `POST /captures`.

    Arcade API: Add a capture for the session's save slot
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: resolve_capture
@router.get("/captures/{capture_id}/resolve")
async def resolve_capture(capture_id: str) -> ResolveCaptureResponse:
    """Stub for `GET /captures/{capture_id}/resolve`.

    Client API: View / download a capture
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_capture
@router.patch("/captures/{capture_id}")
async def update_capture(
    capture_id: str, body: UpdateCaptureRequest
) -> UpdateCaptureResponse:
    """Stub for `PATCH /captures/{capture_id}`.

    Client API: Rename a capture or change its caption
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_capture
@router.delete("/captures/{capture_id}", status_code=204)
async def delete_capture(capture_id: str) -> None:
    """Stub for `DELETE /captures/{capture_id}`.

    Client API: Delete a capture
    """
    raise HTTPException(status_code=501, detail="Not implemented")
