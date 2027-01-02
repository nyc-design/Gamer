"""Saves Route of the Saves API: Save slots, the checkout that leases a slot to a session, save uploads, branches and versions. A branch identifier is written once per version, and restoring an older version copies it into a new branch.

Every endpoint is a stub that answers 501 and has no auth dependency yet. An endpoint that takes a save is one multipart request, with its request model as JSON in the form field `request` and the save as `file`. `export_version` answers with the save's bytes.
"""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Response, UploadFile
from gamer_shared.contracts.saves_contracts.saves_contracts import (
    CreateBranchRequest,
    CreateBranchResponse,
    CreateCheckoutRequest,
    CreateCheckoutResponse,
    CreateSlotRequest,
    CreateSlotResponse,
    CreateSlotSaveRequest,
    CreateSlotSaveResponse,
    ExportVersionQuery,
    GetSlotResponse,
    ListSlotsResponse,
    ListVersionsResponse,
    SaveSlotKind,
    UpdateCheckoutResponse,
    UpdateSlotRequest,
    UpdateSlotResponse,
    UpdateVersionRequest,
    UpdateVersionResponse,
)
from gamer_shared.http.files import FILE_RESPONSE, JsonPart
from gamer_shared.pagination import PageQuery

router = APIRouter(prefix="/api", tags=["saves-route"])


# STUB: list_slots
@router.get("/slots")
async def list_slots(
    game_id: str, kind: SaveSlotKind | None = None
) -> ListSlotsResponse:
    """Stub for `GET /slots`.

    Client API: List save slots for a game, with current version, its play time and console clock, and checkout status
    Client API: List the save slots of a game with the kind of each, save or save state, so the two are shown apart, and with the emulator a slot requires when its saves load in one emulator only
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_slot
@router.post("/slots")
async def create_slot(
    body: Annotated[CreateSlotRequest, JsonPart(CreateSlotRequest)],
    file: UploadFile | None = None,
) -> CreateSlotResponse:
    """Stub for `POST /slots`.

    Client API: Create an empty save slot, with a clock mode and a console clock for its first session when the user chose them
    Client API: Create a save slot for save states, which names the one emulator whose states it holds. A slot keeps its kind and a state slot keeps its emulator, so neither can be changed later
    Client API: Create a save slot from an uploaded save, which becomes the first version of the branch the slot is pinned to
    Client API: Create a save slot from the latest version of a branch of another slot, as the start of a new history
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_slot
@router.get("/slots/{slot_id}")
async def get_slot(slot_id: str) -> GetSlotResponse:
    """Stub for `GET /slots/{slot_id}`.

    Client API: Show save slot details
    Client API: Show the clock settings of a save slot, which are the clock mode, the gap of the paused mode and the console clock set for the next session
    Client API: List the branches of a save slot with its details, each with its identifier, its latest version, the version it split off after, whether it is ended and whether the slot is pinned to it. A branch is not stored: it is the versions that carry its identifier plus the versions they grew out of
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_slot
@router.patch("/slots/{slot_id}")
async def update_slot(slot_id: str, body: UpdateSlotRequest) -> UpdateSlotResponse:
    """Stub for `PATCH /slots/{slot_id}`.

    Client API: Rename a save slot
    Client API: Set how the console clock of a save slot moves between sessions. With real the emulator uses the real clock. With paused the clock stops between sessions, so a session starts at the clock of the version it loads plus a gap the user sets. With running the clock keeps going, so a session starts at that clock plus the real time since the version was saved
    Client API: Set the console clock the next session starts at, to begin a playthrough on a chosen date or to jump to one, or remove it
    Client API: Pin a save slot to another branch, named by its branch identifier. A slot is pinned to a whole branch and never to an older version of one, so its current version is always the latest version of the pinned branch
    Client API: Reject a change of the pinned branch or version while the slot is checked out
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_slot
@router.delete("/slots/{slot_id}", status_code=204)
async def delete_slot(slot_id: str) -> None:
    """Stub for `DELETE /slots/{slot_id}`.

    Client API: Delete a save slot with its versions and branches (blocked while checked out)
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_slot_save
@router.post("/slots/{slot_id}/saves")
async def create_slot_save(
    slot_id: str,
    body: Annotated[CreateSlotSaveRequest, JsonPart(CreateSlotSaveRequest)],
    file: UploadFile,
) -> CreateSlotSaveResponse:
    """Stub for `POST /slots/{slot_id}/saves`.

    Client API: Upload a save to a slot, with no lease, as one raw file or one archive with paths relative to the save root. The Saves API adds it as the next version of the branch the slot is pinned to, and the slot stays pinned to that branch. The request names the client the save came from, and the emulator and the ROM facts when the save is in an emulator's layout
    Client API: Reject an upload with no lease while the slot is checked out
    Arcade API: Save the session's files under its lease as one archive with paths relative to the save root, or as one raw file when the save is a single file, without naming a parent version. The request names the emulator and the ROM facts again, because the lease does not store them, and the client the save came from. The first save of a lease follows the version that was checked out, and each later save follows the lease's previous save. The lease stays active and each save renews it, so a session can save many times, and the answer has the new version with its branch, which the session shows as its save result
    Arcade API: Make no new version when the files are identical to the lease's previous save, so a repeated call is harmless. A change of the in-game clock alone is a change, so it makes a new version
    Arcade API: Store the save of a state slot as the emulator's own file, without converting it. For a save slot, set the emulator the slot requires when a save arrives that cannot be converted for another emulator
    Arcade API: Record the console clock that the client reports for the moment of the save, and add the seconds played since the previous save, which the client also reports, to the play time of the version's history. The first save that reports a console clock clears the clock the user set for the next session
    Arcade API: Accept a save under a lease that has expired. When another lease holds the slot by then, or the slot's current version is no longer the save's parent, the save starts a side branch and the slot stays pinned where it is
    Arcade API: Pin an empty slot to the branch its first save starts. An empty slot has no versions, so that save has no parent and starts a branch
    Arcade API: Give each new version its branch identifier once, when it is created: the branch of its parent when it is the parent's first child, and its own identifier when it is a later child or has no parent
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_checkout
@router.post("/checkouts")
async def create_checkout(body: CreateCheckoutRequest) -> CreateCheckoutResponse:
    """Stub for `POST /checkouts`.

    Arcade API: Check out the save slot named in the request for an emulator, which is refused while another lease on the slot is active. The request names the emulator, its core and options, the profile where the emulator keeps saves per profile, the ROM facts of the release, which the caller got from the Games API, and whether the client can set the emulator's clock (the lease and when it expires, the version that was checked out, the paths the emulator saves to, and the console clock to start the emulator at, which is left out when the slot uses the real clock)
    Arcade API: Work out the console clock a session starts at. It is the clock the user set for the next session when there is one. Otherwise it is the clock of the checked out version plus the slot's gap (paused), or plus the real time since that version was saved (running)
    Arcade API: Refuse to check out a slot that requires another emulator than the one the request names, which is so for every save state slot and for a save that cannot be converted
    Arcade API: Refuse to check out a slot whose clock mode is paused or running for a client that cannot set the emulator's clock, because the game would see the real date
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_checkout
@router.patch("/checkouts/{lease_id}")
async def update_checkout(lease_id: str) -> UpdateCheckoutResponse:
    """Stub for `PATCH /checkouts/{lease_id}`.

    Arcade API: Renew a lease before it expires, so a session that has not saved for a long time keeps its slot
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_checkout
@router.delete("/checkouts/{lease_id}", status_code=204)
async def delete_checkout(lease_id: str) -> None:
    """Stub for `DELETE /checkouts/{lease_id}`.

    Arcade API: Release the lease of a checked out save slot, when the session ends or when the slot was not used. Saving never releases it
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_branch
@router.post("/branches")
async def create_branch(body: CreateBranchRequest) -> CreateBranchResponse:
    """Stub for `POST /branches`.

    Client API: Restore the older version named in the request as a new branch. The Saves API makes a copy of the version with a new identifier and the same parent, and the copy is the first version of the new branch, so the branch the version came from keeps every version. The copy names the version it copies, and has its console clock and play time
    Client API: Reject restoring a version while its slot is checked out
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_branch
@router.delete("/branches/{branch_id}", status_code=204)
async def delete_branch(branch_id: str) -> None:
    """Stub for `DELETE /branches/{branch_id}`.

    Client API: End a branch, which hides it, by marking the version the branch is named after as ended
    Client API: Reject ending a branch while its slot is checked out
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_versions
@router.get("/versions")
async def list_versions(
    slot_id: str, page: PageQuery, branch_id: str | None = None
) -> ListVersionsResponse:
    """Stub for `GET /versions`.

    Client API: List the save versions of a save slot with the parent, the branch, the client it came from, the console clock and the play time of each, or only the versions of the branch given in the query
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_version
@router.patch("/versions/{version_id}")
async def update_version(
    version_id: str, body: UpdateVersionRequest
) -> UpdateVersionResponse:
    """Stub for `PATCH /versions/{version_id}`.

    Client API: Keep a save version, so automatic pruning skips it, or stop keeping it
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: export_version
@router.get("/versions/{version_id}/export", **FILE_RESPONSE)
async def export_version(
    version_id: str, query: Annotated[ExportVersionQuery, Query()]
) -> Response:
    """Stub for `GET /versions/{version_id}/export`.

    Client API: Download a save version as it is stored, or converted for a chosen emulator as one raw file or one archive with paths relative to the save root
    Arcade API: Download the version that was checked out as one archive converted for the session's emulator, in which every path is relative to the emulator's save root, as in RomM. The request names the emulator and the ROM facts, and the Saves API converts the version as it sends it, so it stores no converted copy. A save state is sent as it is stored. The archive of a PC game names a place with the first folder of each path, which is game for the install folder and prefix for the Proton prefix
    """
    raise HTTPException(status_code=501, detail="Not implemented")
