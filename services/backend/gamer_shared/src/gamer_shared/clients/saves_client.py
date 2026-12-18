# gamer_shared/clients/saves_client.py

"""Calls to saves-api, one method per endpoint, named after its route function.

Generated from saves-api's OpenAPI schema by
services/backend/scripts/generate_clients.py. Do not edit: change the route or
its contract in ``saves_contracts``, then regenerate.
"""

from __future__ import annotations

from gamer_shared.contracts.saves_contracts import CaptureSummary, CheckOutSaveSlotRequest, CreateCaptureRequest, CreateFromWorkingFilesRequest, CreateSaveSlotRequest, Download, FinalizeSaveSlotRequest, ImportSaveRequest, RecordWorkingFileRequest, SaveCheckout, SaveSlotSummary, SaveVersionSummary, UpdateCaptureRequest, UpdateSaveSlotRequest, UpdateSaveVersionRequest
from gamer_shared.core.services import Service
from gamer_shared.http.internal_transport import InternalTransport
from gamer_shared.pagination import Page
from pydantic import TypeAdapter


class SavesClient:
    def __init__(self, transport: InternalTransport) -> None:
        self.transport = transport


    async def list_save_slots(self, *, limit: int = 50, offset: int = 0, game_id: str | None = None, emulator: str | None = None, on_behalf_of: str | None = None) -> Page[SaveSlotSummary]:
        """``GET /api/saves``: Lists slots owned by `user_id`. Optional `game_id` and `emulator` narrow the selection. Skip `offset` slots and return up to `limit`."""

        response = await self.transport.get(Service.SAVES_API, "/api/saves", params={key: value for key, value in {"limit": limit, "offset": offset, "game_id": game_id, "emulator": emulator}.items() if value is not None}, on_behalf_of=on_behalf_of)

        return TypeAdapter(Page[SaveSlotSummary]).validate_python(response.json())


    async def list_save_slots_all_pages(self, *, game_id: str | None = None, emulator: str | None = None, on_behalf_of: str | None = None) -> list[SaveSlotSummary]:
        """``GET /api/saves``, every page: Lists slots owned by `user_id`. Optional `game_id` and `emulator` narrow the selection. Skip `offset` slots and return up to `limit`."""

        items = await self.transport.get_all_pages(Service.SAVES_API, "/api/saves", params={key: value for key, value in {"game_id": game_id, "emulator": emulator}.items() if value is not None}, on_behalf_of=on_behalf_of)

        return TypeAdapter(list[SaveSlotSummary]).validate_python(items)


    async def create_save_slot(self, body: CreateSaveSlotRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SaveSlotSummary:
        """``POST /api/saves``: Creates an empty slot for `user_id` using the name, kind and game or emulator in `body`."""

        response = await self.transport.post(Service.SAVES_API, "/api/saves", json=TypeAdapter(CreateSaveSlotRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return SaveSlotSummary.model_validate(response.json())


    async def get_save_slot(self, save_slot_id: str, *, on_behalf_of: str | None = None) -> SaveSlotSummary:
        """``GET /api/saves/{save_slot_id}``: Returns the slot identified by `save_slot_id` for its owner `user_id`."""

        response = await self.transport.get(Service.SAVES_API, f"/api/saves/{save_slot_id}", on_behalf_of=on_behalf_of)

        return SaveSlotSummary.model_validate(response.json())


    async def update_save_slot(self, save_slot_id: str, body: UpdateSaveSlotRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SaveSlotSummary:
        """``PATCH /api/saves/{save_slot_id}``: Changes only the metadata fields supplied in `body` on `save_slot_id` owned by `user_id`."""

        response = await self.transport.patch(Service.SAVES_API, f"/api/saves/{save_slot_id}", json=TypeAdapter(UpdateSaveSlotRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return SaveSlotSummary.model_validate(response.json())


    async def delete_save_slot(self, save_slot_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/saves/{save_slot_id}``: Deletes the slot identified by `save_slot_id` for its owner `user_id`."""

        await self.transport.delete(Service.SAVES_API, f"/api/saves/{save_slot_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def list_save_versions(self, save_slot_id: str, *, limit: int = 50, offset: int = 0, on_behalf_of: str | None = None) -> Page[SaveVersionSummary]:
        """``GET /api/saves/{save_slot_id}/versions``: Lists the history of `save_slot_id` for `user_id`. Skip `offset` versions and return up to `limit`."""

        response = await self.transport.get(Service.SAVES_API, f"/api/saves/{save_slot_id}/versions", params={"limit": limit, "offset": offset}, on_behalf_of=on_behalf_of)

        return TypeAdapter(Page[SaveVersionSummary]).validate_python(response.json())


    async def list_save_versions_all_pages(self, save_slot_id: str, *, on_behalf_of: str | None = None) -> list[SaveVersionSummary]:
        """``GET /api/saves/{save_slot_id}/versions``, every page: Lists the history of `save_slot_id` for `user_id`. Skip `offset` versions and return up to `limit`."""

        items = await self.transport.get_all_pages(Service.SAVES_API, f"/api/saves/{save_slot_id}/versions", on_behalf_of=on_behalf_of)

        return TypeAdapter(list[SaveVersionSummary]).validate_python(items)


    async def get_save_version(self, save_slot_id: str, version_id: str, *, on_behalf_of: str | None = None) -> SaveVersionSummary:
        """``GET /api/saves/{save_slot_id}/versions/{version_id}``: Returns metadata for `version_id` in `save_slot_id` owned by `user_id`."""

        response = await self.transport.get(Service.SAVES_API, f"/api/saves/{save_slot_id}/versions/{version_id}", on_behalf_of=on_behalf_of)

        return SaveVersionSummary.model_validate(response.json())


    async def update_save_version(self, save_slot_id: str, version_id: str, body: UpdateSaveVersionRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SaveVersionSummary:
        """``PATCH /api/saves/{save_slot_id}/versions/{version_id}``: Pins or unpins `version_id` in `save_slot_id` for `user_id` using `body`. Deleted versions cannot be pinned."""

        response = await self.transport.patch(Service.SAVES_API, f"/api/saves/{save_slot_id}/versions/{version_id}", json=TypeAdapter(UpdateSaveVersionRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return SaveVersionSummary.model_validate(response.json())


    async def delete_save_version(self, save_slot_id: str, version_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/saves/{save_slot_id}/versions/{version_id}``: Marks an unpinned, non-current `version_id` deleted in `save_slot_id` owned by `user_id`. Keeps its history record."""

        await self.transport.delete(Service.SAVES_API, f"/api/saves/{save_slot_id}/versions/{version_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def restore_save_version(self, save_slot_id: str, version_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SaveVersionSummary:
        """``POST /api/saves/{save_slot_id}/versions/{version_id}/restore``: Restores the files and clock of live `version_id` into a new checkpoint in `save_slot_id` owned by `user_id`."""

        response = await self.transport.post(Service.SAVES_API, f"/api/saves/{save_slot_id}/versions/{version_id}/restore", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return SaveVersionSummary.model_validate(response.json())


    async def import_save(self, save_slot_id: str, body: ImportSaveRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SaveVersionSummary:
        """``POST /api/saves/{save_slot_id}/import``: Imports the stored file named in `body` as a version of `save_slot_id` for `user_id`."""

        response = await self.transport.post(Service.SAVES_API, f"/api/saves/{save_slot_id}/import", json=TypeAdapter(ImportSaveRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return SaveVersionSummary.model_validate(response.json())


    async def export_save(self, save_slot_id: str, *, version_id: str | None = None, on_behalf_of: str | None = None) -> Download:
        """``GET /api/saves/{save_slot_id}/export``: Returns a temporary download for `user_id` and `save_slot_id`. Omit `version_id` for the current version."""

        response = await self.transport.get(Service.SAVES_API, f"/api/saves/{save_slot_id}/export", params={key: value for key, value in {"version_id": version_id}.items() if value is not None}, on_behalf_of=on_behalf_of)

        return Download.model_validate(response.json())


    async def check_out_save_slot(self, save_slot_id: str, body: CheckOutSaveSlotRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SaveCheckout:
        """``POST /api/saves/{save_slot_id}/checkout``: Locks `save_slot_id` for the session and arcade in `body` on behalf of `user_id`. Returns the base version and native file paths."""

        response = await self.transport.post(Service.SAVES_API, f"/api/saves/{save_slot_id}/checkout", json=TypeAdapter(CheckOutSaveSlotRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return SaveCheckout.model_validate(response.json())


    async def finalize_save_slot(self, save_slot_id: str, body: FinalizeSaveSlotRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SaveVersionSummary:
        """``POST /api/saves/{save_slot_id}/finalize``: Finalizes flushed files for `save_slot_id` owned by `user_id` using the session and base version in `body`."""

        response = await self.transport.post(Service.SAVES_API, f"/api/saves/{save_slot_id}/finalize", json=TypeAdapter(FinalizeSaveSlotRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return SaveVersionSummary.model_validate(response.json())


    async def release_save_slot(self, save_slot_id: str, session_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/saves/{save_slot_id}/checkout/{session_id}``: Releases `save_slot_id` for `user_id` without finalizing only if `session_id` holds the checkout."""

        await self.transport.delete(Service.SAVES_API, f"/api/saves/{save_slot_id}/checkout/{session_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def record_working_file(self, save_slot_id: str, body: RecordWorkingFileRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``PUT /api/saves/{save_slot_id}/working-files``: Records a WebDAV write or deletion from `body` for the checkout of `save_slot_id` owned by `user_id`."""

        await self.transport.put(Service.SAVES_API, f"/api/saves/{save_slot_id}/working-files", json=TypeAdapter(RecordWorkingFileRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def create_save_slot_from_working_files(self, save_slot_id: str, body: CreateFromWorkingFilesRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SaveSlotSummary:
        """``POST /api/saves/{save_slot_id}/from-working-files``: Creates a separate slot for `user_id` from the paths in `body` without ending the checkout of `save_slot_id`."""

        response = await self.transport.post(Service.SAVES_API, f"/api/saves/{save_slot_id}/from-working-files", json=TypeAdapter(CreateFromWorkingFilesRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return SaveSlotSummary.model_validate(response.json())


    async def list_captures(self, *, limit: int = 50, offset: int = 0, slot_id: str | None = None, session_id: str | None = None, on_behalf_of: str | None = None) -> Page[CaptureSummary]:
        """``GET /api/captures``: Lists captures for `user_id`, optionally filtered by `slot_id` and `session_id`. Skip `offset` results and return up to `limit`."""

        response = await self.transport.get(Service.SAVES_API, "/api/captures", params={key: value for key, value in {"limit": limit, "offset": offset, "slot_id": slot_id, "session_id": session_id}.items() if value is not None}, on_behalf_of=on_behalf_of)

        return TypeAdapter(Page[CaptureSummary]).validate_python(response.json())


    async def list_captures_all_pages(self, *, slot_id: str | None = None, session_id: str | None = None, on_behalf_of: str | None = None) -> list[CaptureSummary]:
        """``GET /api/captures``, every page: Lists captures for `user_id`, optionally filtered by `slot_id` and `session_id`. Skip `offset` results and return up to `limit`."""

        items = await self.transport.get_all_pages(Service.SAVES_API, "/api/captures", params={key: value for key, value in {"slot_id": slot_id, "session_id": session_id}.items() if value is not None}, on_behalf_of=on_behalf_of)

        return TypeAdapter(list[CaptureSummary]).validate_python(items)


    async def create_capture(self, body: CreateCaptureRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CaptureSummary:
        """``POST /api/captures``: Registers the screenshot or clip in `body` against a playthrough owned by `user_id`."""

        response = await self.transport.post(Service.SAVES_API, "/api/captures", json=TypeAdapter(CreateCaptureRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CaptureSummary.model_validate(response.json())


    async def get_capture(self, capture_id: str, *, on_behalf_of: str | None = None) -> CaptureSummary:
        """``GET /api/captures/{capture_id}``: Returns metadata for `capture_id` owned by `user_id`."""

        response = await self.transport.get(Service.SAVES_API, f"/api/captures/{capture_id}", on_behalf_of=on_behalf_of)

        return CaptureSummary.model_validate(response.json())


    async def update_capture(self, capture_id: str, body: UpdateCaptureRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CaptureSummary:
        """``PATCH /api/captures/{capture_id}``: Renames `capture_id` owned by `user_id` using the file name in `body`."""

        response = await self.transport.patch(Service.SAVES_API, f"/api/captures/{capture_id}", json=TypeAdapter(UpdateCaptureRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CaptureSummary.model_validate(response.json())


    async def delete_capture(self, capture_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/captures/{capture_id}``: Deletes `capture_id` for its owner `user_id` without changing save history."""

        await self.transport.delete(Service.SAVES_API, f"/api/captures/{capture_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def download_capture(self, capture_id: str, *, on_behalf_of: str | None = None) -> Download:
        """``GET /api/captures/{capture_id}/download``: Returns a temporary download for `capture_id` owned by `user_id`."""

        response = await self.transport.get(Service.SAVES_API, f"/api/captures/{capture_id}/download", on_behalf_of=on_behalf_of)

        return Download.model_validate(response.json())
