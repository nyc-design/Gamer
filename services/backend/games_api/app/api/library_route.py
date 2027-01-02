"""Library Route of the Games API: The games a user owns, each with its releases, DLC and files. Adds, identifies, moves and deletes them, and resolves the download link of a file.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.contracts.games_contracts.library_contracts import (
    CreateLibraryDlcRequest,
    CreateLibraryDlcResponse,
    CreateLibraryItemRequest,
    CreateLibraryItemResponse,
    CreateLibraryReleaseRequest,
    CreateLibraryReleaseResponse,
    GetLibraryItemResponse,
    ListLibraryFilesResponse,
    ListLibraryItemsResponse,
    ResolveLibraryFileResponse,
    UpdateLibraryDlcRequest,
    UpdateLibraryDlcResponse,
    UpdateLibraryItemRequest,
    UpdateLibraryItemResponse,
    UpdateLibraryReleaseRequest,
    UpdateLibraryReleaseResponse,
)

router = APIRouter(prefix="/api/library", tags=["library-route"])


# STUB: create_library_item
@router.post("")
async def create_library_item(
    body: CreateLibraryItemRequest,
) -> CreateLibraryItemResponse:
    """Stub for `POST /library`.

    Client API: Game addition, which adds the game to the library with its first release
    Client API: Fill the executable path of the first release of a PC game when the data of its store names the executable, and leave it empty otherwise
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_library_items
@router.get("")
async def list_library_items() -> ListLibraryItemsResponse:
    """Stub for `GET /library`.

    Client API: List and search games
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_library_files
@router.get("/files")
async def list_library_files() -> ListLibraryFilesResponse:
    """Stub for `GET /library/files`.

    Arcade API: List the files a session launches for the library item given in the query, with their sizes, relative paths and roles for the session WebDAV, which are the files of the release named in the query, or of the preferred or most recently added release when the query names none, the compatible DLC and a generated playlist for a multi-disc game
    Arcade API: Get the ROM facts of the release with its files, which are the file name the emulator loads and the title identifier, save identifier, features and game identifiers that Sigil read from that file, to pass them on to the Saves API when a save slot is checked out. The Saves API does not call the Games API, so every caller passes these facts on
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_library_item
@router.get("/{item_id}")
async def get_library_item(item_id: str) -> GetLibraryItemResponse:
    """Stub for `GET /library/{item_id}`.

    Client API: Game library details with every release and DLC, their files, identification, warnings and addition progress
    Arcade API: Get a game's library details, to confirm that the user has the game and to read its platform for the Arcade API's own check that a session's games are on one platform
    Arcade API: Get release type and store IDs of a PC game
    Arcade API: Check release availability for a game added during a session
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_library_item
@router.patch("/{item_id}")
async def update_library_item(
    item_id: str, body: UpdateLibraryItemRequest
) -> UpdateLibraryItemResponse:
    """Stub for `PATCH /library/{item_id}`.

    Client API: Set or clear the preferred release of a game
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_library_item
@router.delete("/{item_id}", status_code=204)
async def delete_library_item(item_id: str) -> None:
    """Stub for `DELETE /library/{item_id}`.

    Client API: Delete games
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_library_release
@router.post("/releases")
async def create_library_release(
    body: CreateLibraryReleaseRequest,
) -> CreateLibraryReleaseResponse:
    """Stub for `POST /library/releases`.

    Client API: Add another release of a game from a source entry, an upload, a torrent or a link
    Client API: Fill the executable path of a new PC release when the data of its store names the executable, and leave it empty otherwise
    Client API: Add an update to a release, which creates a new release and keeps the release it was added to
    Client API: Replace a release of a game, keeping the old release until the new one is ready
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_library_release
@router.patch("/releases/{release_id}")
async def update_library_release(
    release_id: str, body: UpdateLibraryReleaseRequest
) -> UpdateLibraryReleaseResponse:
    """Stub for `PATCH /library/releases/{release_id}`.

    Client API: Correct the identification of a release
    Client API: Set the executable path of a PC release to one of its files
    Client API: Move the storage location of a release
    Client API: Dismiss identification warnings of a release
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_library_release
@router.delete("/releases/{release_id}", status_code=204)
async def delete_library_release(release_id: str) -> None:
    """Stub for `DELETE /library/releases/{release_id}`.

    Client API: Delete a release, and its files when no other release or DLC uses them
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_library_dlc
@router.post("/dlc")
async def create_library_dlc(body: CreateLibraryDlcRequest) -> CreateLibraryDlcResponse:
    """Stub for `POST /library/dlc`.

    Client API: DLC addition
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_library_dlc
@router.patch("/dlc/{dlc_id}")
async def update_library_dlc(
    dlc_id: str, body: UpdateLibraryDlcRequest
) -> UpdateLibraryDlcResponse:
    """Stub for `PATCH /library/dlc/{dlc_id}`.

    Client API: Correct the identification of a DLC
    Client API: Move the storage location of a DLC
    Client API: Dismiss identification warnings of a DLC
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_library_dlc
@router.delete("/dlc/{dlc_id}", status_code=204)
async def delete_library_dlc(dlc_id: str) -> None:
    """Stub for `DELETE /library/dlc/{dlc_id}`.

    Client API: Delete a DLC of a game
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: resolve_library_file
@router.get("/files/{file_id}/resolve")
async def resolve_library_file(file_id: str) -> ResolveLibraryFileResponse:
    """Stub for `GET /library/files/{file_id}/resolve`.

    Client API: Resolve the download link of a file of a release or a DLC, so that a user can download the file
    Arcade API: Resolve the download link of a game file, at the moment the session WebDAV reads the file
    """
    raise HTTPException(status_code=501, detail="Not implemented")
