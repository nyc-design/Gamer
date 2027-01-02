# gamer_shared/clients/saves_client.py

"""Calls to saves-api, one method per endpoint, named after its route function.

Generated from saves-api's OpenAPI schema by
services/backend/scripts/generate_clients.py. Do not edit: change the route or
its contract in ``saves_contracts``, then regenerate.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from gamer_shared.contracts.saves_contracts import CaptureSummary, CreateBranchRequest, CreateBranchResponse, CreateCaptureRequest, CreateCaptureResponse, CreateCheckoutRequest, CreateCheckoutResponse, CreateSlotRequest, CreateSlotResponse, CreateSlotSaveRequest, CreateSlotSaveResponse, GetSlotResponse, ListCapturesResponse, ListSlotsResponse, ListVersionsResponse, ResolveCaptureResponse, SaveVersionSummary, UpdateCaptureRequest, UpdateCaptureResponse, UpdateCheckoutResponse, UpdateSlotRequest, UpdateSlotResponse, UpdateVersionRequest, UpdateVersionResponse
from gamer_shared.core.services import Service
from gamer_shared.http.files import FilePart
from gamer_shared.http.internal_transport import InternalTransport
from pydantic import TypeAdapter
import httpx


class SavesClient:
    def __init__(self, transport: InternalTransport) -> None:
        self.transport = transport


    async def list_slots(self, game_id: str, *, kind: str | None = None, on_behalf_of: str | None = None) -> ListSlotsResponse:
        """``GET /api/slots``: Stub for `GET /slots`.

Client API: List save slots for a game, with current version, its play time and console clock, and checkout status
Client API: List the save slots of a game with the kind of each, save or save state, so the two are shown apart, and with the emulator a slot requires when its saves load in one emulator only
        """

        response = await self.transport.get(Service.SAVES_API, "/api/slots", params={key: value for key, value in {"game_id": game_id, "kind": kind}.items() if value is not None}, on_behalf_of=on_behalf_of)

        return ListSlotsResponse.model_validate(response.json())


    async def create_slot(self, body: CreateSlotRequest, *, file: FilePart | None = None, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateSlotResponse:
        """``POST /api/slots``: Stub for `POST /slots`.

Client API: Create an empty save slot, with a clock mode and a console clock for its first session when the user chose them
Client API: Create a save slot for save states, which names the one emulator whose states it holds. A slot keeps its kind and a state slot keeps its emulator, so neither can be changed later
Client API: Create a save slot from an uploaded save, which becomes the first version of the branch the slot is pinned to
Client API: Create a save slot from the latest version of a branch of another slot, as the start of a new history
        """

        response = await self.transport.post(Service.SAVES_API, "/api/slots", data={"request": TypeAdapter(CreateSlotRequest).dump_json(body, exclude_unset=True).decode()}, files={name: part.as_httpx() for name, part in {"file": file}.items() if part is not None}, on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateSlotResponse.model_validate(response.json())


    async def get_slot(self, slot_id: str, *, on_behalf_of: str | None = None) -> GetSlotResponse:
        """``GET /api/slots/{slot_id}``: Stub for `GET /slots/{slot_id}`.

Client API: Show save slot details
Client API: Show the clock settings of a save slot, which are the clock mode, the gap of the paused mode and the console clock set for the next session
Client API: List the branches of a save slot with its details, each with its identifier, its latest version, the version it split off after, whether it is ended and whether the slot is pinned to it. A branch is not stored: it is the versions that carry its identifier plus the versions they grew out of
        """

        response = await self.transport.get(Service.SAVES_API, f"/api/slots/{slot_id}", on_behalf_of=on_behalf_of)

        return GetSlotResponse.model_validate(response.json())


    async def update_slot(self, slot_id: str, body: UpdateSlotRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateSlotResponse:
        """``PATCH /api/slots/{slot_id}``: Stub for `PATCH /slots/{slot_id}`.

Client API: Rename a save slot
Client API: Set how the console clock of a save slot moves between sessions. With real the emulator uses the real clock. With paused the clock stops between sessions, so a session starts at the clock of the version it loads plus a gap the user sets. With running the clock keeps going, so a session starts at that clock plus the real time since the version was saved
Client API: Set the console clock the next session starts at, to begin a playthrough on a chosen date or to jump to one, or remove it
Client API: Pin a save slot to another branch, named by its branch identifier. A slot is pinned to a whole branch and never to an older version of one, so its current version is always the latest version of the pinned branch
Client API: Reject a change of the pinned branch or version while the slot is checked out
        """

        response = await self.transport.patch(Service.SAVES_API, f"/api/slots/{slot_id}", json=TypeAdapter(UpdateSlotRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateSlotResponse.model_validate(response.json())


    async def delete_slot(self, slot_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/slots/{slot_id}``: Stub for `DELETE /slots/{slot_id}`.

Client API: Delete a save slot with its versions and branches (blocked while checked out)
        """

        await self.transport.delete(Service.SAVES_API, f"/api/slots/{slot_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def create_slot_save(self, slot_id: str, body: CreateSlotSaveRequest, file: FilePart, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateSlotSaveResponse:
        """``POST /api/slots/{slot_id}/saves``: Stub for `POST /slots/{slot_id}/saves`.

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

        response = await self.transport.post(Service.SAVES_API, f"/api/slots/{slot_id}/saves", data={"request": TypeAdapter(CreateSlotSaveRequest).dump_json(body, exclude_unset=True).decode()}, files={name: part.as_httpx() for name, part in {"file": file}.items() if part is not None}, on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateSlotSaveResponse.model_validate(response.json())


    async def create_checkout(self, body: CreateCheckoutRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateCheckoutResponse:
        """``POST /api/checkouts``: Stub for `POST /checkouts`.

Arcade API: Check out the save slot named in the request for an emulator, which is refused while another lease on the slot is active. The request names the emulator, its core and options, the profile where the emulator keeps saves per profile, the ROM facts of the release, which the caller got from the Games API, and whether the client can set the emulator's clock (the lease and when it expires, the version that was checked out, the paths the emulator saves to, and the console clock to start the emulator at, which is left out when the slot uses the real clock)
Arcade API: Work out the console clock a session starts at. It is the clock the user set for the next session when there is one. Otherwise it is the clock of the checked out version plus the slot's gap (paused), or plus the real time since that version was saved (running)
Arcade API: Refuse to check out a slot that requires another emulator than the one the request names, which is so for every save state slot and for a save that cannot be converted
Arcade API: Refuse to check out a slot whose clock mode is paused or running for a client that cannot set the emulator's clock, because the game would see the real date
        """

        response = await self.transport.post(Service.SAVES_API, "/api/checkouts", json=TypeAdapter(CreateCheckoutRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateCheckoutResponse.model_validate(response.json())


    async def update_checkout(self, lease_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateCheckoutResponse:
        """``PATCH /api/checkouts/{lease_id}``: Stub for `PATCH /checkouts/{lease_id}`.

Arcade API: Renew a lease before it expires, so a session that has not saved for a long time keeps its slot
        """

        response = await self.transport.patch(Service.SAVES_API, f"/api/checkouts/{lease_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateCheckoutResponse.model_validate(response.json())


    async def delete_checkout(self, lease_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/checkouts/{lease_id}``: Stub for `DELETE /checkouts/{lease_id}`.

Arcade API: Release the lease of a checked out save slot, when the session ends or when the slot was not used. Saving never releases it
        """

        await self.transport.delete(Service.SAVES_API, f"/api/checkouts/{lease_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def create_branch(self, body: CreateBranchRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateBranchResponse:
        """``POST /api/branches``: Stub for `POST /branches`.

Client API: Restore the older version named in the request as a new branch. The Saves API makes a copy of the version with a new identifier and the same parent, and the copy is the first version of the new branch, so the branch the version came from keeps every version. The copy names the version it copies, and has its console clock and play time
Client API: Reject restoring a version while its slot is checked out
        """

        response = await self.transport.post(Service.SAVES_API, "/api/branches", json=TypeAdapter(CreateBranchRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateBranchResponse.model_validate(response.json())


    async def delete_branch(self, branch_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/branches/{branch_id}``: Stub for `DELETE /branches/{branch_id}`.

Client API: End a branch, which hides it, by marking the version the branch is named after as ended
Client API: Reject ending a branch while its slot is checked out
        """

        await self.transport.delete(Service.SAVES_API, f"/api/branches/{branch_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def list_versions(self, slot_id: str, *, branch_id: str | None = None, limit: int = 50, offset: int = 0, on_behalf_of: str | None = None) -> ListVersionsResponse:
        """``GET /api/versions``: Stub for `GET /versions`.

Client API: List the save versions of a save slot with the parent, the branch, the client it came from, the console clock and the play time of each, or only the versions of the branch given in the query
        """

        response = await self.transport.get(Service.SAVES_API, "/api/versions", params={key: value for key, value in {"slot_id": slot_id, "branch_id": branch_id, "limit": limit, "offset": offset}.items() if value is not None}, on_behalf_of=on_behalf_of)

        return ListVersionsResponse.model_validate(response.json())


    async def list_versions_all_pages(self, slot_id: str, *, branch_id: str | None = None, on_behalf_of: str | None = None) -> list[SaveVersionSummary]:
        """``GET /api/versions``, every page: Stub for `GET /versions`.

Client API: List the save versions of a save slot with the parent, the branch, the client it came from, the console clock and the play time of each, or only the versions of the branch given in the query
        """

        items = await self.transport.get_all_pages(Service.SAVES_API, "/api/versions", page_key="versions", params={key: value for key, value in {"slot_id": slot_id, "branch_id": branch_id}.items() if value is not None}, on_behalf_of=on_behalf_of)

        return TypeAdapter(list[SaveVersionSummary]).validate_python(items)


    async def update_version(self, version_id: str, body: UpdateVersionRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateVersionResponse:
        """``PATCH /api/versions/{version_id}``: Stub for `PATCH /versions/{version_id}`.

Client API: Keep a save version, so automatic pruning skips it, or stop keeping it
        """

        response = await self.transport.patch(Service.SAVES_API, f"/api/versions/{version_id}", json=TypeAdapter(UpdateVersionRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateVersionResponse.model_validate(response.json())


    @asynccontextmanager
    async def export_version(self, version_id: str, *, emulator: str | None = None, core: str | None = None, option: list[str] | None = None, profile: str | None = None, rom_file_name: str | None = None, rom_title_id: str | None = None, rom_save_id: str | None = None, rom_features: int | None = None, rom_game_id: list[str] | None = None, rom_steam_app_id: str | None = None, on_behalf_of: str | None = None) -> AsyncIterator[httpx.Response]:
        """``GET /api/versions/{version_id}/export``: Stub for `GET /versions/{version_id}/export`.

Client API: Download a save version as it is stored, or converted for a chosen emulator as one raw file or one archive with paths relative to the save root
Arcade API: Download the version that was checked out as one archive converted for the session's emulator, in which every path is relative to the emulator's save root, as in RomM. The request names the emulator and the ROM facts, and the Saves API converts the version as it sends it, so it stores no converted copy. A save state is sent as it is stored. The archive of a PC game names a place with the first folder of each path, which is game for the install folder and prefix for the Proton prefix
        """

        # The body is not read yet, so the caller can pass a large file on without holding it in memory.
        async with self.transport.stream(Service.SAVES_API, "GET", f"/api/versions/{version_id}/export", params={key: value for key, value in {"emulator": emulator, "core": core, "option": option, "profile": profile, "rom_file_name": rom_file_name, "rom_title_id": rom_title_id, "rom_save_id": rom_save_id, "rom_features": rom_features, "rom_game_id": rom_game_id, "rom_steam_app_id": rom_steam_app_id}.items() if value is not None}, on_behalf_of=on_behalf_of) as response:
            yield response


    async def list_captures(self, *, game_id: str | None = None, slot_id: str | None = None, limit: int = 50, offset: int = 0, on_behalf_of: str | None = None) -> ListCapturesResponse:
        """``GET /api/captures``: Stub for `GET /captures`.

Client API: List captures for a game / save slot
        """

        response = await self.transport.get(Service.SAVES_API, "/api/captures", params={key: value for key, value in {"game_id": game_id, "slot_id": slot_id, "limit": limit, "offset": offset}.items() if value is not None}, on_behalf_of=on_behalf_of)

        return ListCapturesResponse.model_validate(response.json())


    async def list_captures_all_pages(self, *, game_id: str | None = None, slot_id: str | None = None, on_behalf_of: str | None = None) -> list[CaptureSummary]:
        """``GET /api/captures``, every page: Stub for `GET /captures`.

Client API: List captures for a game / save slot
        """

        items = await self.transport.get_all_pages(Service.SAVES_API, "/api/captures", page_key="captures", params={key: value for key, value in {"game_id": game_id, "slot_id": slot_id}.items() if value is not None}, on_behalf_of=on_behalf_of)

        return TypeAdapter(list[CaptureSummary]).validate_python(items)


    async def create_capture(self, body: CreateCaptureRequest, file: FilePart, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateCaptureResponse:
        """``POST /api/captures``: Stub for `POST /captures`.

Arcade API: Add a capture for the session's save slot
        """

        response = await self.transport.post(Service.SAVES_API, "/api/captures", data={"request": TypeAdapter(CreateCaptureRequest).dump_json(body, exclude_unset=True).decode()}, files={name: part.as_httpx() for name, part in {"file": file}.items() if part is not None}, on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateCaptureResponse.model_validate(response.json())


    async def resolve_capture(self, capture_id: str, *, on_behalf_of: str | None = None) -> ResolveCaptureResponse:
        """``GET /api/captures/{capture_id}/resolve``: Stub for `GET /captures/{capture_id}/resolve`.

Client API: View / download a capture
        """

        response = await self.transport.get(Service.SAVES_API, f"/api/captures/{capture_id}/resolve", on_behalf_of=on_behalf_of)

        return ResolveCaptureResponse.model_validate(response.json())


    async def update_capture(self, capture_id: str, body: UpdateCaptureRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateCaptureResponse:
        """``PATCH /api/captures/{capture_id}``: Stub for `PATCH /captures/{capture_id}`.

Client API: Rename a capture or change its caption
        """

        response = await self.transport.patch(Service.SAVES_API, f"/api/captures/{capture_id}", json=TypeAdapter(UpdateCaptureRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateCaptureResponse.model_validate(response.json())


    async def delete_capture(self, capture_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/captures/{capture_id}``: Stub for `DELETE /captures/{capture_id}`.

Client API: Delete a capture
        """

        await self.transport.delete(Service.SAVES_API, f"/api/captures/{capture_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)
