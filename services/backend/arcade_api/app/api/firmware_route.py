"""Firmware Route of the Arcade API: The firmware files a platform needs, required and added.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.contracts.arcade_contracts.firmware_contracts import (
    CreateFirmwareRequest,
    CreateFirmwareResponse,
    ListFirmwareResponse,
)

router = APIRouter(prefix="/api", tags=["firmware-route"])


# STUB: list_firmware
@router.get("/firmware")
async def list_firmware() -> ListFirmwareResponse:
    """Stub for `GET /firmware`.

    Client API: List required and added firmware files
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_firmware
@router.post("/firmware")
async def create_firmware(body: CreateFirmwareRequest) -> CreateFirmwareResponse:
    """Stub for `POST /firmware`.

    Client API: Add firmware file
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_firmware
@router.delete("/firmware/{firmware_id}", status_code=204)
async def delete_firmware(firmware_id: str) -> None:
    """Stub for `DELETE /firmware/{firmware_id}`.

    Client API: Delete firmware file
    """
    raise HTTPException(status_code=501, detail="Not implemented")
