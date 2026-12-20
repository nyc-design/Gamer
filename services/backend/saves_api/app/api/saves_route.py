"""Saves Route: save slots, the lease a client holds on a slot, and save versions.

A client creates a slot once with `create_save_slot`. To play, it finds the slot with `list_save_slots`, takes it with `check_out_save_slot`, sends each new save with `add_save_version` and gives the slot back with `release_save_slot`.

`check_out_save_slot` creates a lease, which lasts `SAVE_LEASE_SECONDS` (six hours by default) or until `release_save_slot`. While the lease lasts, no other client can check the slot out or change it. `add_save_version` accepts the lease's ID even after the lease has ended. The new version becomes current when the slot's current version is still the one the lease started from. Otherwise another client changed the slot in the meantime, and the new version becomes a branch that the user can make current with `update_save_slot`. To download one save, it finds the version with `list_save_slots` and `list_save_versions` and fetches it with `export_save_version`.

No route deletes a version. Making another version current with `update_save_slot` leaves the old one in the history, and pruning later deletes the files of old versions and keeps their records. Only `delete_save_slot` removes version records.
"""

from typing import Annotated, Any

from fastapi import APIRouter, HTTPException, Query, Request, Response
from gamer_shared.contracts.saves_contracts import (
    SAVE_LEASE_EXPIRES_AT_HEADER,
    SAVE_LEASE_ID_HEADER,
    SAVE_VERSION_ID_HEADER,
    SIGIL_MEDIA_TYPE,
    AddedSaveVersion,
    AddSaveVersionRequest,
    CheckOutSaveSlotRequest,
    CreateSaveSlotRequest,
    ExportSaveVersionRequest,
    ListSaveSlotsRequest,
    ListSaveVersionsRequest,
    SaveSlotSummary,
    SaveVersionSummary,
    ToggleSaveVersionPinRequest,
    UpdateSaveSlotRequest,
)
from gamer_shared.pagination import Page

from app.api import ReadUserId, WriteUserId

router = APIRouter(
    prefix="/api/saves",
    tags=["saves-route"],
    responses={501: {"description": "Not implemented"}},
)

# How a route declares a Sigil binary, so that the method on `SavesClient` sends or yields raw bytes.
SIGIL_BODY: dict[str, Any] = {
    "content": {SIGIL_MEDIA_TYPE: {"schema": {"type": "string", "format": "binary"}}}
}
TAKES_SIGIL_BINARY: dict[str, Any] = {"requestBody": SIGIL_BODY | {"required": True}}
MAY_TAKE_SIGIL_BINARY: dict[str, Any] = {"requestBody": SIGIL_BODY}
SIGIL_RESPONSE: dict[str, Any] = SIGIL_BODY | {
    "description": "The version's Sigil binary",
    "headers": {SAVE_VERSION_ID_HEADER: {"schema": {"type": "string"}}},
}
CHECKOUT_HEADERS: dict[str, Any] = {
    SAVE_VERSION_ID_HEADER: {"schema": {"type": "string"}},
    SAVE_LEASE_ID_HEADER: {"schema": {"type": "string"}},
    SAVE_LEASE_EXPIRES_AT_HEADER: {"schema": {"type": "string", "format": "date-time"}},
}


# --- save slots ---


# STUB: create_save_slot
@router.post("/slots", status_code=201, openapi_extra=MAY_TAKE_SIGIL_BINARY)
async def create_save_slot(
    query: Annotated[CreateSaveSlotRequest, Query()],
    request: Request,
    user_id: WriteUserId,
) -> SaveSlotSummary:
    """Creates a slot for `user_id` and returns it with its first version. `query` names the game, the slot's name and kind, and optionally the version of another slot to start from. `request` carries the Sigil binary to start from as its body, or an empty body. With neither a source version nor a binary, the first version is empty."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_save_slots
@router.get("/slots")
async def list_save_slots(
    query: Annotated[ListSaveSlotsRequest, Query()],
    user_id: ReadUserId,
) -> Page[SaveSlotSummary]:
    """Lists the slots that `user_id` has for the game named in `query`, each with its current version. `query` also carries `limit` and `offset`."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_save_slot
@router.get("/slots/{save_slot_id}")
async def get_save_slot(save_slot_id: str, user_id: ReadUserId) -> SaveSlotSummary:
    """Returns the slot `save_slot_id` of `user_id` with its current version."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_save_slot
@router.patch("/slots/{save_slot_id}")
async def update_save_slot(
    save_slot_id: str, body: UpdateSaveSlotRequest, user_id: WriteUserId
) -> SaveSlotSummary:
    """Changes the slot `save_slot_id` of `user_id` and returns it. `body` names another live version of the slot to make current, branches to end, or a new name, favourite mark or tags. When the new current version does not descend from the version that was current, the version that was current joins the slot's `branch_version_ids`. Ending a branch removes its newest version from `branch_version_ids` and keeps every version in the history. Every change is refused with 409 while a lease holds the slot."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_save_slot
@router.delete("/slots/{save_slot_id}", status_code=204)
async def delete_save_slot(save_slot_id: str, user_id: WriteUserId) -> None:
    """Deletes the slot `save_slot_id` of `user_id`, together with every version of the slot, pinned or not, and the files of those versions. Refused with 409 while a lease holds the slot."""
    raise HTTPException(status_code=501, detail="Not implemented")


# --- leases ---


# STUB: check_out_save_slot
@router.post(
    "/slots/{save_slot_id}/checkout",
    response_class=Response,
    responses={
        200: SIGIL_RESPONSE | {"headers": CHECKOUT_HEADERS},
        204: {
            "description": "The current version has no file yet",
            "headers": CHECKOUT_HEADERS,
        },
    },
)
async def check_out_save_slot(
    save_slot_id: str, body: CheckOutSaveSlotRequest, user_id: WriteUserId
) -> Response:
    """Creates a lease on the slot `save_slot_id` of `user_id` and answers with the Sigil binary of the slot's current version. The response headers name the new lease, the end of the lease and the current version, which is the version the lease starts from. `body` can name the play session that checks the slot out. Refused with 409 while another lease holds the slot."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: add_save_version
@router.post(
    "/slots/{save_slot_id}/versions", status_code=201, openapi_extra=TAKES_SIGIL_BINARY
)
async def add_save_version(
    save_slot_id: str,
    query: Annotated[AddSaveVersionRequest, Query()],
    request: Request,
    user_id: WriteUserId,
) -> AddedSaveVersion:
    """Adds a version to the slot `save_slot_id` of `user_id`, and returns it and whether it became current. `query` names the lease that `check_out_save_slot` created, and describes what wrote the save. `request` carries the Sigil binary as its body. The new version becomes current when the slot's current version is still the one the lease started from, whether or not the lease has ended. Otherwise the new version joins the slot's `branch_version_ids`. Refused with 409 while a different lease holds the slot. Adding a version prunes the slot's old versions."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: release_save_slot
@router.delete("/slots/{save_slot_id}/checkout/{lease_id}", status_code=204)
async def release_save_slot(
    save_slot_id: str, lease_id: str, user_id: WriteUserId
) -> None:
    """Ends the lease `lease_id` on the slot `save_slot_id` of `user_id`, so the slot can be checked out and changed again. Changes nothing when the lease has already ended."""
    raise HTTPException(status_code=501, detail="Not implemented")


# --- save versions ---


# STUB: list_save_versions
@router.get("/versions")
async def list_save_versions(
    query: Annotated[ListSaveVersionsRequest, Query()],
    user_id: ReadUserId,
) -> Page[SaveVersionSummary]:
    """Lists versions of `user_id`, newest first, including the ones whose files pruning deleted. `query` names either one slot or one game, whose slots are then all listed, and carries `limit` and `offset`."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_save_version
@router.get("/versions/{version_id}")
async def get_save_version(version_id: str, user_id: ReadUserId) -> SaveVersionSummary:
    """Returns the details of the version `version_id`, which must be in a slot of `user_id`."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: toggle_save_version_pin
@router.put("/versions/{version_id}/pin")
async def toggle_save_version_pin(
    version_id: str, body: ToggleSaveVersionPinRequest, user_id: WriteUserId
) -> SaveVersionSummary:
    """Pins or unpins the version `version_id`, which must be in a slot of `user_id`, and returns it. `body` says which. Pruning never deletes the file of a pinned version. A version whose file is already deleted cannot be pinned."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: export_save_version
@router.get(
    "/export",
    response_class=Response,
    responses={200: SIGIL_RESPONSE},
)
async def export_save_version(
    query: Annotated[ExportSaveVersionRequest, Query()], user_id: ReadUserId
) -> Response:
    """Answers with the Sigil binary of one version of `user_id`, without a lease. `query` names either the version, or a slot, whose current version is then sent. Answers 404 when the version has no file, because the slot is empty or pruning deleted the file."""
    raise HTTPException(status_code=501, detail="Not implemented")
