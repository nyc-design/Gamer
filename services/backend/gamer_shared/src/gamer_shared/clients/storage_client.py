# gamer_shared/clients/storage_client.py

"""Calls to storage-api, one method per endpoint, named after its route function.

Generated from storage-api's OpenAPI schema by
services/backend/scripts/generate_clients.py. Do not edit: change the route or
its contract in ``storage_contracts``, then regenerate.
"""

from __future__ import annotations

from gamer_shared.contracts.storage_contracts import CreateFileRequest, CreateFileResponse, GetFileResponse, GetTorrentResponse, ResolveFileResponse, SetFileContentResponse, UpdateFileRequest, UpdateFileResponse
from gamer_shared.core.services import Service
from gamer_shared.http.internal_transport import InternalTransport
from pydantic import TypeAdapter


class StorageClient:
    def __init__(self, transport: InternalTransport) -> None:
        self.transport = transport


    async def create_file(self, body: CreateFileRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateFileResponse:
        """``POST /api/files``: Stub for `POST /files`.

Saves API: Create the storage record of a save file in a user's cloud storage
Saves API: Create the storage record of a capture file in a user's cloud storage
Games API: Add file(s) from torrent to debrid service
Games API: Create the storage record of a file in cloud storage, either for content that is uploaded next or as a copy of a file link or of a current storage file
Games API: Add file(s) to storage records from http links
Games API: Create the storage record of a game/platform/manufacturer asset
Arcade API: Create the storage record of a new emulator package, tool package or firmware file in user's cloud storage
        """

        response = await self.transport.post(Service.STORAGE_API, "/api/files", json=TypeAdapter(CreateFileRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateFileResponse.model_validate(response.json())


    async def set_file_content(self, file_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SetFileContentResponse:
        """``PUT /api/files/{file_id}/content``: Stub for `PUT /files/{file_id}/content`.

Saves API: Upload the content of a save file to a user's cloud storage
Saves API: Upload the content of a capture file to a user's cloud storage
Games API: Upload the content of a file to cloud storage
Games API: Upload the content of a game/platform/manufacturer asset
Arcade API: Upload the content of a new emulator package, tool package or firmware file to user's cloud storage
        """

        response = await self.transport.put(Service.STORAGE_API, f"/api/files/{file_id}/content", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return SetFileContentResponse.model_validate(response.json())


    async def get_file(self, file_id: str, *, on_behalf_of: str | None = None) -> GetFileResponse:
        """``GET /api/files/{file_id}``: Stub for `GET /files/{file_id}`.

Games API: Get file status / details
        """

        response = await self.transport.get(Service.STORAGE_API, f"/api/files/{file_id}", on_behalf_of=on_behalf_of)

        return GetFileResponse.model_validate(response.json())


    async def update_file(self, file_id: str, body: UpdateFileRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateFileResponse:
        """``PATCH /api/files/{file_id}``: Stub for `PATCH /files/{file_id}`.

Saves API: Move save file
Games API: Move file(s) to another storage location
        """

        response = await self.transport.patch(Service.STORAGE_API, f"/api/files/{file_id}", json=TypeAdapter(UpdateFileRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateFileResponse.model_validate(response.json())


    async def delete_file(self, file_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/files/{file_id}``: Stub for `DELETE /files/{file_id}`.

Saves API: Delete save file from user's cloud storage
Saves API: Delete capture file from a user's cloud storage
Games API: Delete files
Games API: Delete assets
Arcade API: Delete emulator package, tool package or firmware file from user's cloud storage
        """

        await self.transport.delete(Service.STORAGE_API, f"/api/files/{file_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def resolve_file(self, file_id: str, *, on_behalf_of: str | None = None) -> ResolveFileResponse:
        """``GET /api/files/{file_id}/resolve``: Stub for `GET /files/{file_id}/resolve`.

Saves API: Resolve save file download link from a user's cloud storage
Saves API: Resolve capture file download link from a user's cloud storage
Games API: Resolve file(s) download links from debrid service, http links, or cloud storage
Games API: Download game/platform/manufacturer assets
Arcade API: Resolve emulator package, tool package or firmware file download link from user's cloud storage
        """

        response = await self.transport.get(Service.STORAGE_API, f"/api/files/{file_id}/resolve", on_behalf_of=on_behalf_of)

        return ResolveFileResponse.model_validate(response.json())


    async def get_torrent(self, info_hash: str, *, on_behalf_of: str | None = None) -> GetTorrentResponse:
        """``GET /api/torrents/{info_hash}``: Stub for `GET /torrents/{info_hash}`.

Games API: Check if a torrent is cached
        """

        response = await self.transport.get(Service.STORAGE_API, f"/api/torrents/{info_hash}", on_behalf_of=on_behalf_of)

        return GetTorrentResponse.model_validate(response.json())
