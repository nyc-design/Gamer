"""Controller Mappings Route of the Arcade API: Controller mappings, each for one emulator and platform, and the controls a mapping can bind.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.contracts.arcade_contracts.controller_mappings_contracts import (
    CreateControllerMappingRequest,
    CreateControllerMappingResponse,
    GetControllerMappingResponse,
    ListControllerMappingControlsResponse,
    ListControllerMappingsResponse,
    UpdateControllerMappingRequest,
    UpdateControllerMappingResponse,
)

router = APIRouter(prefix="/api", tags=["controller-mappings-route"])


# STUB: list_controller_mappings
@router.get("/controller-mappings")
async def list_controller_mappings() -> ListControllerMappingsResponse:
    """Stub for `GET /controller-mappings`.

    Client API: List controller mappings
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_controller_mapping
@router.post("/controller-mappings")
async def create_controller_mapping(
    body: CreateControllerMappingRequest,
) -> CreateControllerMappingResponse:
    """Stub for `POST /controller-mappings`.

    Client API: Create new controller mapping
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_controller_mapping_controls
@router.get("/controller-mappings/controls")
async def list_controller_mapping_controls() -> ListControllerMappingControlsResponse:
    """Stub for `GET /controller-mappings/controls`.

    Client API: List available controls for controller mappings, for the emulator and platform given in the query
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_controller_mapping
@router.get("/controller-mappings/{mapping_id}")
async def get_controller_mapping(mapping_id: str) -> GetControllerMappingResponse:
    """Stub for `GET /controller-mappings/{mapping_id}`.

    Client API: Show controller mapping details
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_controller_mapping
@router.patch("/controller-mappings/{mapping_id}")
async def update_controller_mapping(
    mapping_id: str, body: UpdateControllerMappingRequest
) -> UpdateControllerMappingResponse:
    """Stub for `PATCH /controller-mappings/{mapping_id}`.

    Client API: Modify controller mapping
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_controller_mapping
@router.delete("/controller-mappings/{mapping_id}", status_code=204)
async def delete_controller_mapping(mapping_id: str) -> None:
    """Stub for `DELETE /controller-mappings/{mapping_id}`.

    Client API: Delete controller mapping
    """
    raise HTTPException(status_code=501, detail="Not implemented")
