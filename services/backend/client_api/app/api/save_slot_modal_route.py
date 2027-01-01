"""Save Slot Modal Route of the Client API: Serves the Save Slot Modal: the first endpoint loads what it shows, and the others are its actions.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException

from app.models.contracts.save_slot_modal_contracts import (
    CopySaveSlotBranchRequest,
    CopySaveSlotBranchResponse,
    CreateSaveSlotSaveRequest,
    CreateSaveSlotSaveResponse,
    ExportSaveSlotVersionResponse,
    GetSaveSlotResponse,
    RestoreSaveSlotVersionRequest,
    RestoreSaveSlotVersionResponse,
    SetSaveSlotBranchRequest,
    SetSaveSlotBranchResponse,
    SetSaveSlotNameRequest,
    SetSaveSlotNameResponse,
    SetSaveSlotVersionKeepRequest,
    SetSaveSlotVersionKeepResponse,
)

router = APIRouter(prefix="/api", tags=["save-slot-modal-route"])


# STUB: get_save_slot
@router.get("/save-slots/{slot_id}")
async def get_save_slot(slot_id: str) -> GetSaveSlotResponse:
    """Stub for `GET /save-slots/{slot_id}`.

    Save Slot Modal: Show save slot details, with the branch the slot is pinned to, the latest version of that branch, and whether the slot is checked out, which turns off uploading, pinning, going back, ending a branch and deleting
    Save Slot Modal: List the other branches of the slot, each with the version it split off after and its latest version
    Save Slot Modal: List the save versions of a branch when the user expands them
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: set_save_slot_name
@router.put("/save-slots/{slot_id}/name")
async def set_save_slot_name(
    slot_id: str, body: SetSaveSlotNameRequest
) -> SetSaveSlotNameResponse:
    """Stub for `PUT /save-slots/{slot_id}/name`.

    Save Slot Modal: Rename a save slot
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: set_save_slot_branch
@router.put("/save-slots/{slot_id}/branch")
async def set_save_slot_branch(
    slot_id: str, body: SetSaveSlotBranchRequest
) -> SetSaveSlotBranchResponse:
    """Stub for `PUT /save-slots/{slot_id}/branch`.

    Save Slot Modal: Pin the slot to another branch
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_save_slot_branch
@router.delete("/save-slots/branches/{branch_id}", status_code=204)
async def delete_save_slot_branch(branch_id: str) -> None:
    """Stub for `DELETE /save-slots/branches/{branch_id}`.

    Save Slot Modal: End a branch, which hides it
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_save_slot_save
@router.post("/save-slots/{slot_id}/saves")
async def create_save_slot_save(
    slot_id: str, body: CreateSaveSlotSaveRequest
) -> CreateSaveSlotSaveResponse:
    """Stub for `POST /save-slots/{slot_id}/saves`.

    Save Slot Modal: Upload a save to the slot, which becomes the next version of the branch the slot is pinned to
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: set_save_slot_version_keep
@router.put("/save-slots/versions/{version_id}/keep")
async def set_save_slot_version_keep(
    version_id: str, body: SetSaveSlotVersionKeepRequest
) -> SetSaveSlotVersionKeepResponse:
    """Stub for `PUT /save-slots/versions/{version_id}/keep`.

    Save Slot Modal: Keep a save version, so automatic pruning skips it, or stop keeping it
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: restore_save_slot_version
@router.post("/save-slots/versions/{version_id}/restore")
async def restore_save_slot_version(
    version_id: str, body: RestoreSaveSlotVersionRequest
) -> RestoreSaveSlotVersionResponse:
    """Stub for `POST /save-slots/versions/{version_id}/restore`.

    Save Slot Modal: Restore an older version, which makes a copy of it as the first version of a new branch and pins the slot to that branch, so the branch it came from keeps every version
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: export_save_slot_version
@router.get("/save-slots/versions/{version_id}/export")
async def export_save_slot_version(version_id: str) -> ExportSaveSlotVersionResponse:
    """Stub for `GET /save-slots/versions/{version_id}/export`.

    Save Slot Modal: Download a save version in a chosen format
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: copy_save_slot_branch
@router.post("/save-slots/branches/{branch_id}/copy")
async def copy_save_slot_branch(
    branch_id: str, body: CopySaveSlotBranchRequest
) -> CopySaveSlotBranchResponse:
    """Stub for `POST /save-slots/branches/{branch_id}/copy`.

    Save Slot Modal: Create a save slot
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_save_slot
@router.delete("/save-slots/{slot_id}", status_code=204)
async def delete_save_slot(slot_id: str) -> None:
    """Stub for `DELETE /save-slots/{slot_id}`.

    Save Slot Modal: Delete a save slot
    """
    raise HTTPException(status_code=501, detail="Not implemented")
