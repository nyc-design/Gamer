"""Saves Route: save slots, the checkout a session holds on a slot, and save versions.

A client creates a slot once with `create_save_slot`. To play, it finds the slot with `list_save_slots`, takes it with `check_out_save_slot`, sends each new save with `add_save_version` and gives the slot back with `release_save_slot`. To download one save, it finds the version with `list_save_slots` and `list_save_versions` and fetches it with `export_save_version`.

No route deletes a version. Making another version current with `update_save_slot` leaves the old one in the history, and pruning later deletes the files of old versions and keeps their records. Only `delete_save_slot` removes version records.
"""

from typing import Annotated, Any

from fastapi import APIRouter, HTTPException, Query, Request, Response
from gamer_shared.clients import NO_GENERATED_CLIENT
from gamer_shared.contracts.saves_contracts import (
    SAVE_CHECKOUT_EXPIRES_AT_HEADER,
    SAVE_VERSION_ID_HEADER,
    SIGIL_MEDIA_TYPE,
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

# The client generator writes JSON calls only, so a route that takes or answers with a Sigil binary has no method on `SavesClient` yet.
SIGIL_BODY: dict[str, Any] = {
    "content": {SIGIL_MEDIA_TYPE: {"schema": {"type": "string", "format": "binary"}}}
}
TAKES_SIGIL_BINARY = NO_GENERATED_CLIENT | {
    "requestBody": SIGIL_BODY | {"required": True}
}
MAY_TAKE_SIGIL_BINARY = NO_GENERATED_CLIENT | {"requestBody": SIGIL_BODY}
SIGIL_RESPONSE: dict[str, Any] = SIGIL_BODY | {
    "description": "The version's Sigil binary",
    "headers": {SAVE_VERSION_ID_HEADER: {"schema": {"type": "string"}}},
}
CHECKOUT_HEADERS: dict[str, Any] = {
    SAVE_VERSION_ID_HEADER: {"schema": {"type": "string"}},
    SAVE_CHECKOUT_EXPIRES_AT_HEADER: {
        "schema": {"type": "string", "format": "date-time"}
    },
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
    """Changes the slot `save_slot_id` of `user_id` and returns it. `body` names another live version of the slot to make current, or a new name, favourite mark or tags. Making another version current is refused while the slot is checked out."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_save_slot
@router.delete("/slots/{save_slot_id}", status_code=204)
async def delete_save_slot(save_slot_id: str, user_id: WriteUserId) -> None:
    """Deletes the slot `save_slot_id` of `user_id`, together with every version of the slot, pinned or not, and the files of those versions. Refused while the slot is checked out."""
    raise HTTPException(status_code=501, detail="Not implemented")


# --- checkouts ---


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
    openapi_extra=NO_GENERATED_CLIENT,
)
async def check_out_save_slot(
    save_slot_id: str, body: CheckOutSaveSlotRequest, user_id: WriteUserId
) -> Response:
    """Locks the slot `save_slot_id` of `user_id` for the session and arcade named in `body`, and answers with the Sigil binary of the slot's current version. The response headers name that version and the end of the checkout's lease. Refused with 409 while another session holds the slot."""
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
) -> SaveVersionSummary:
    """Adds a version to the slot `save_slot_id` of `user_id` and returns it. `query` names the session, which must hold the slot's checkout, says whether the new version becomes the current version, and describes what wrote the save. `request` carries the Sigil binary as its body. Adding a version prunes the slot's old versions."""
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: release_save_slot
@router.delete("/slots/{save_slot_id}/checkout/{session_id}", status_code=204)
async def release_save_slot(
    save_slot_id: str, session_id: str, user_id: WriteUserId
) -> None:
    """Releases the checkout of the slot `save_slot_id` of `user_id`. Changes nothing when `session_id` does not hold the checkout."""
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
    openapi_extra=NO_GENERATED_CLIENT,
)
async def export_save_version(
    query: Annotated[ExportSaveVersionRequest, Query()], user_id: ReadUserId
) -> Response:
    """Answers with the Sigil binary of one version of `user_id`, without a checkout. `query` names either the version, or a slot, whose current version is then sent. Answers 404 when the version has no file, because the slot is empty or pruning deleted the file."""
    raise HTTPException(status_code=501, detail="Not implemented")
