"""Arcades Route of the Arcade API: The arcades of a user for the web app: lists them with their online status, issues enrollment codes and removes an arcade.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.contracts.arcade_contracts.arcades_contracts import (
    CreateArcadeEnrollmentCodeRequest,
    CreateArcadeEnrollmentCodeResponse,
    ListArcadesResponse,
)

router = APIRouter(prefix="/api", tags=["arcades-route"])


# STUB: list_arcades
@router.get("/arcades")
async def list_arcades() -> ListArcadesResponse:
    """Stub for `GET /arcades`.

    Client API: Show list of available arcades
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_arcade_enrollment_code
@router.post("/arcades/enrollment-codes")
async def create_arcade_enrollment_code(
    body: CreateArcadeEnrollmentCodeRequest,
) -> CreateArcadeEnrollmentCodeResponse:
    """Stub for `POST /arcades/enrollment-codes`.

    Client API: Create a one-time enrollment code for a signed-in user, which the user gives to the Arcade Agent on a new machine
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_arcade
@router.delete("/arcades/{arcade_id}", status_code=204)
async def delete_arcade(arcade_id: str) -> None:
    """Stub for `DELETE /arcades/{arcade_id}`.

    Client API: Delete an arcade
    """
    raise HTTPException(status_code=501, detail="Not implemented")
