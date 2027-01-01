"""Files Route of the Storage API: Registers, uploads, copies, resolves and deletes a file on a storage provider or a debrid service.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.contracts.storage_contracts.files_contracts import (
    CreateFileRequest,
    CreateFileResponse,
    GetFileResponse,
    ResolveFileResponse,
    SetFileContentResponse,
    UpdateFileRequest,
    UpdateFileResponse,
)

router = APIRouter(prefix="/api", tags=["files-route"])


# STUB: create_file
@router.post("/files")
async def create_file(body: CreateFileRequest) -> CreateFileResponse:
    """Stub for `POST /files`.

    Saves API: Create the storage record of a save file in a user's cloud storage
    Saves API: Create the storage record of a capture file in a user's cloud storage
    Games API: Add file(s) from torrent to debrid service
    Games API: Create the storage record of a file in cloud storage, either for content that is uploaded next or as a copy of a file link or of a current storage file
    Games API: Add file(s) to storage records from http links
    Games API: Create the storage record of a game/platform/manufacturer asset
    Arcade API: Create the storage record of a new emulator package, tool package or firmware file in user's cloud storage
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: set_file_content
@router.put("/files/{file_id}/content")
async def set_file_content(file_id: str) -> SetFileContentResponse:
    """Stub for `PUT /files/{file_id}/content`.

    Saves API: Upload the content of a save file to a user's cloud storage
    Saves API: Upload the content of a capture file to a user's cloud storage
    Games API: Upload the content of a file to cloud storage
    Games API: Upload the content of a game/platform/manufacturer asset
    Arcade API: Upload the content of a new emulator package, tool package or firmware file to user's cloud storage
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_file
@router.get("/files/{file_id}")
async def get_file(file_id: str) -> GetFileResponse:
    """Stub for `GET /files/{file_id}`.

    Games API: Get file status / details
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: resolve_file
@router.get("/files/{file_id}/resolve")
async def resolve_file(file_id: str) -> ResolveFileResponse:
    """Stub for `GET /files/{file_id}/resolve`.

    Saves API: Resolve save file download link from a user's cloud storage
    Saves API: Resolve capture file download link from a user's cloud storage
    Games API: Resolve file(s) download links from debrid service, http links, or cloud storage
    Games API: Download game/platform/manufacturer assets
    Arcade API: Resolve emulator package, tool package or firmware file download link from user's cloud storage
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_file
@router.patch("/files/{file_id}")
async def update_file(file_id: str, body: UpdateFileRequest) -> UpdateFileResponse:
    """Stub for `PATCH /files/{file_id}`.

    Saves API: Move save file
    Games API: Move file(s) to another storage location
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_file
@router.delete("/files/{file_id}", status_code=204)
async def delete_file(file_id: str) -> None:
    """Stub for `DELETE /files/{file_id}`.

    Saves API: Delete save file from user's cloud storage
    Saves API: Delete capture file from a user's cloud storage
    Games API: Delete files
    Games API: Delete assets
    Arcade API: Delete emulator package, tool package or firmware file from user's cloud storage
    """
    raise HTTPException(status_code=501, detail="Not implemented")
