# gamer_shared/clients/saves_client.py

"""Calls to saves-api, one method per endpoint, named after its route function.

Generated from saves-api's OpenAPI schema by
services/backend/scripts/generate_clients.py. Do not edit: change the route or
its contract in ``saves_contracts``, then regenerate.
"""

from __future__ import annotations

from gamer_shared.contracts.saves_contracts import CaptureSummary, CreateCaptureRequest, Download, SaveSlotSummary, SaveVersionSummary, ToggleSaveVersionPinRequest, UpdateCaptureRequest, UpdateSaveSlotRequest
from gamer_shared.core.services import Service
from gamer_shared.http.internal_transport import InternalTransport
from gamer_shared.pagination import Page
from pydantic import TypeAdapter


class SavesClient:
    def __init__(self, transport: InternalTransport) -> None:
        self.transport = transport


    async def list_save_slots(self, game_id: str, *, limit: int = 50, offset: int = 0, on_behalf_of: str | None = None) -> Page[SaveSlotSummary]:
        """``GET /api/saves/slots``: Lists the slots that `user_id` has for the game named in `query`, each with its current version. `query` also carries `limit` and `offset`."""

        response = await self.transport.get(Service.SAVES_API, "/api/saves/slots", params={"limit": limit, "offset": offset, "game_id": game_id}, on_behalf_of=on_behalf_of)

        return TypeAdapter(Page[SaveSlotSummary]).validate_python(response.json())


    async def list_save_slots_all_pages(self, game_id: str, *, on_behalf_of: str | None = None) -> list[SaveSlotSummary]:
        """``GET /api/saves/slots``, every page: Lists the slots that `user_id` has for the game named in `query`, each with its current version. `query` also carries `limit` and `offset`."""

        items = await self.transport.get_all_pages(Service.SAVES_API, "/api/saves/slots", params={"game_id": game_id}, on_behalf_of=on_behalf_of)

        return TypeAdapter(list[SaveSlotSummary]).validate_python(items)


    async def get_save_slot(self, save_slot_id: str, *, on_behalf_of: str | None = None) -> SaveSlotSummary:
        """``GET /api/saves/slots/{save_slot_id}``: Returns the slot `save_slot_id` of `user_id` with its current version."""

        response = await self.transport.get(Service.SAVES_API, f"/api/saves/slots/{save_slot_id}", on_behalf_of=on_behalf_of)

        return SaveSlotSummary.model_validate(response.json())


    async def update_save_slot(self, save_slot_id: str, body: UpdateSaveSlotRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SaveSlotSummary:
        """``PATCH /api/saves/slots/{save_slot_id}``: Changes the slot `save_slot_id` of `user_id` and returns it. `body` names another live version of the slot to make current, or a new name, favourite mark or tags. Making another version current is refused while the slot is checked out."""

        response = await self.transport.patch(Service.SAVES_API, f"/api/saves/slots/{save_slot_id}", json=TypeAdapter(UpdateSaveSlotRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return SaveSlotSummary.model_validate(response.json())


    async def delete_save_slot(self, save_slot_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/saves/slots/{save_slot_id}``: Deletes the slot `save_slot_id` of `user_id`, together with every version of the slot, pinned or not, and the files of those versions. Refused while the slot is checked out."""

        await self.transport.delete(Service.SAVES_API, f"/api/saves/slots/{save_slot_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def release_save_slot(self, save_slot_id: str, session_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/saves/slots/{save_slot_id}/checkout/{session_id}``: Releases the checkout of the slot `save_slot_id` of `user_id`. Changes nothing when `session_id` does not hold the checkout."""

        await self.transport.delete(Service.SAVES_API, f"/api/saves/slots/{save_slot_id}/checkout/{session_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def list_save_versions(self, *, limit: int = 50, offset: int = 0, save_slot_id: str | None = None, game_id: str | None = None, on_behalf_of: str | None = None) -> Page[SaveVersionSummary]:
        """``GET /api/saves/versions``: Lists versions of `user_id`, newest first, including the ones whose files pruning deleted. `query` names either one slot or one game, whose slots are then all listed, and carries `limit` and `offset`."""

        response = await self.transport.get(Service.SAVES_API, "/api/saves/versions", params={key: value for key, value in {"limit": limit, "offset": offset, "save_slot_id": save_slot_id, "game_id": game_id}.items() if value is not None}, on_behalf_of=on_behalf_of)

        return TypeAdapter(Page[SaveVersionSummary]).validate_python(response.json())


    async def list_save_versions_all_pages(self, *, save_slot_id: str | None = None, game_id: str | None = None, on_behalf_of: str | None = None) -> list[SaveVersionSummary]:
        """``GET /api/saves/versions``, every page: Lists versions of `user_id`, newest first, including the ones whose files pruning deleted. `query` names either one slot or one game, whose slots are then all listed, and carries `limit` and `offset`."""

        items = await self.transport.get_all_pages(Service.SAVES_API, "/api/saves/versions", params={key: value for key, value in {"save_slot_id": save_slot_id, "game_id": game_id}.items() if value is not None}, on_behalf_of=on_behalf_of)

        return TypeAdapter(list[SaveVersionSummary]).validate_python(items)


    async def get_save_version(self, version_id: str, *, on_behalf_of: str | None = None) -> SaveVersionSummary:
        """``GET /api/saves/versions/{version_id}``: Returns the details of the version `version_id`, which must be in a slot of `user_id`."""

        response = await self.transport.get(Service.SAVES_API, f"/api/saves/versions/{version_id}", on_behalf_of=on_behalf_of)

        return SaveVersionSummary.model_validate(response.json())


    async def toggle_save_version_pin(self, version_id: str, body: ToggleSaveVersionPinRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SaveVersionSummary:
        """``PUT /api/saves/versions/{version_id}/pin``: Pins or unpins the version `version_id`, which must be in a slot of `user_id`, and returns it. `body` says which. Pruning never deletes the file of a pinned version. A version whose file is already deleted cannot be pinned."""

        response = await self.transport.put(Service.SAVES_API, f"/api/saves/versions/{version_id}/pin", json=TypeAdapter(ToggleSaveVersionPinRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return SaveVersionSummary.model_validate(response.json())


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
