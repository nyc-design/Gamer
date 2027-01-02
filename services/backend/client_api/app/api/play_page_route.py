"""Play Page Route of the Client API: Serves the Play Page: the first endpoint loads what it shows, and the others are its actions.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException

from app.models.contracts.play_page_contracts import (
    CreateArcadeEnrollmentCodeRequest,
    CreateArcadeEnrollmentCodeResponse,
    ListArcadesResponse,
    ListSessionsResponse,
)

router = APIRouter(prefix="/api", tags=["play-page-route"])


# STUB: list_sessions
@router.get("/sessions")
async def list_sessions() -> ListSessionsResponse:
    """Stub for `GET /sessions`.

    Play Page: List the active sessions, each with its game, arcade and status
    Play Page: List past sessions when the user expands them
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_arcades
@router.get("/arcades")
async def list_arcades() -> ListArcadesResponse:
    """Stub for `GET /arcades`.

    Play Page: Show list of arcades with online status
    Play Page: Show the active sessions of each arcade when the user expands it
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_arcade_enrollment_code
@router.post("/arcades/enrollment-codes")
async def create_arcade_enrollment_code(
    body: CreateArcadeEnrollmentCodeRequest,
) -> CreateArcadeEnrollmentCodeResponse:
    """Stub for `POST /arcades/enrollment-codes`.

    Play Page: Request arcade enrollment code
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_arcade
@router.delete("/arcades/{arcade_id}", status_code=204)
async def delete_arcade(arcade_id: str) -> None:
    """Stub for `DELETE /arcades/{arcade_id}`.

    Play Page: Delete an arcade
    """
    raise HTTPException(status_code=501, detail="Not implemented")
