"""Save slots, immutable versions and the session checkout that owns working files."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from gamer_shared.contracts.saves_contracts import (
    CheckOutSaveSlotRequest,
    CreateFromWorkingFilesRequest,
    CreateSaveSlotRequest,
    Download,
    ExportSaveRequest,
    FinalizeSaveSlotRequest,
    ImportSaveRequest,
    ListSaveSlotsRequest,
    ListSaveVersionsRequest,
    RecordWorkingFileRequest,
    SaveCheckout,
    SaveSlotSummary,
    SaveVersionSummary,
    UpdateSaveSlotRequest,
    UpdateSaveVersionRequest,
)
from gamer_shared.pagination import Page

from app.api import ReadUserId, WriteUserId

router = APIRouter(
    prefix="/api/saves",
    tags=["saves-route"],
    responses={501: {"description": "Not implemented"}},
)


# STUB: list_save_slots
@router.get("")
async def list_save_slots(
    query: Annotated[ListSaveSlotsRequest, Query()],
    user_id: ReadUserId,
) -> Page[SaveSlotSummary]:
    """Lists slots owned by `user_id`. Optional `game_id` and `emulator` narrow the selection. Skip `offset` slots and return up to `limit`."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_save_slot
@router.post("", status_code=201)
async def create_save_slot(
    user_id: WriteUserId, body: CreateSaveSlotRequest
) -> SaveSlotSummary:
    """Creates an empty slot for `user_id` using the name, kind and game or emulator in `body`."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_save_slot
@router.get("/{save_slot_id}")
async def get_save_slot(save_slot_id: str, user_id: ReadUserId) -> SaveSlotSummary:
    """Returns the slot identified by `save_slot_id` for its owner `user_id`."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_save_slot
@router.patch("/{save_slot_id}")
async def update_save_slot(
    user_id: WriteUserId, save_slot_id: str, body: UpdateSaveSlotRequest
) -> SaveSlotSummary:
    """Changes only the metadata fields supplied in `body` on `save_slot_id` owned by `user_id`."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_save_slot
@router.delete("/{save_slot_id}", status_code=204)
async def delete_save_slot(user_id: WriteUserId, save_slot_id: str) -> None:
    """Deletes the slot identified by `save_slot_id` for its owner `user_id`."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_save_versions
@router.get("/{save_slot_id}/versions")
async def list_save_versions(
    save_slot_id: str,
    query: Annotated[ListSaveVersionsRequest, Query()],
    user_id: ReadUserId,
) -> Page[SaveVersionSummary]:
    """Lists the history of `save_slot_id` for `user_id`. Skip `offset` versions and return up to `limit`."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_save_version
@router.get("/{save_slot_id}/versions/{version_id}")
async def get_save_version(
    save_slot_id: str, version_id: str, user_id: ReadUserId
) -> SaveVersionSummary:
    """Returns metadata for `version_id` in `save_slot_id` owned by `user_id`."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_save_version
@router.patch("/{save_slot_id}/versions/{version_id}")
async def update_save_version(
    save_slot_id: str,
    version_id: str,
    body: UpdateSaveVersionRequest,
    user_id: WriteUserId,
) -> SaveVersionSummary:
    """Pins or unpins `version_id` in `save_slot_id` for `user_id` using `body`. Deleted versions cannot be pinned."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: restore_save_version
@router.post("/{save_slot_id}/versions/{version_id}/restore", status_code=201)
async def restore_save_version(
    user_id: WriteUserId, save_slot_id: str, version_id: str
) -> SaveVersionSummary:
    """Restores the files and clock of live `version_id` into a new checkpoint in `save_slot_id` owned by `user_id`."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_save_version
@router.delete("/{save_slot_id}/versions/{version_id}", status_code=204)
async def delete_save_version(
    user_id: WriteUserId, save_slot_id: str, version_id: str
) -> None:
    """Marks an unpinned, non-current `version_id` deleted in `save_slot_id` owned by `user_id`. Keeps its history record."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: import_save
@router.post("/{save_slot_id}/import", status_code=201)
async def import_save(
    user_id: WriteUserId, save_slot_id: str, body: ImportSaveRequest
) -> SaveVersionSummary:
    """Imports the stored file named in `body` as a version of `save_slot_id` for `user_id`."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: export_save
@router.get("/{save_slot_id}/export")
async def export_save(
    save_slot_id: str, query: Annotated[ExportSaveRequest, Query()], user_id: ReadUserId
) -> Download:
    """Returns a temporary download for `user_id` and `save_slot_id`. Omit `version_id` for the current version."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: check_out_save_slot
@router.post("/{save_slot_id}/checkout")
async def check_out_save_slot(
    user_id: WriteUserId, save_slot_id: str, body: CheckOutSaveSlotRequest
) -> SaveCheckout:
    """Locks `save_slot_id` for the session and arcade in `body` on behalf of `user_id`. Returns the base version and native file paths."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: finalize_save_slot
@router.post("/{save_slot_id}/finalize")
async def finalize_save_slot(
    user_id: WriteUserId, save_slot_id: str, body: FinalizeSaveSlotRequest
) -> SaveVersionSummary:
    """Finalizes flushed files for `save_slot_id` owned by `user_id` using the session and base version in `body`."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: release_save_slot
@router.delete("/{save_slot_id}/checkout/{session_id}", status_code=204)
async def release_save_slot(
    user_id: WriteUserId, save_slot_id: str, session_id: str
) -> None:
    """Releases `save_slot_id` for `user_id` without finalizing only if `session_id` holds the checkout."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: record_working_file
@router.put("/{save_slot_id}/working-files", status_code=204)
async def record_working_file(
    user_id: WriteUserId, save_slot_id: str, body: RecordWorkingFileRequest
) -> None:
    """Records a WebDAV write or deletion from `body` for the checkout of `save_slot_id` owned by `user_id`."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_save_slot_from_working_files
@router.post("/{save_slot_id}/from-working-files", status_code=201)
async def create_save_slot_from_working_files(
    user_id: WriteUserId, save_slot_id: str, body: CreateFromWorkingFilesRequest
) -> SaveSlotSummary:
    """Creates a separate slot for `user_id` from the paths in `body` without ending the checkout of `save_slot_id`."""
    raise HTTPException(status_code=501, detail="Not implemented")
