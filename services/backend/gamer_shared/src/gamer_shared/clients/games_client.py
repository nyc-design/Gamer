# gamer_shared/clients/games_client.py

"""Calls to games-api, one method per endpoint, named after its route function.

Generated from games-api's OpenAPI schema by
services/backend/scripts/generate_clients.py. Do not edit: change the route or
its contract in ``games_contracts``, then regenerate.
"""

from __future__ import annotations

from gamer_shared.contracts.games_contracts import CreateAssetRequest, CreateAssetResponse, CreateLibraryDlcRequest, CreateLibraryDlcResponse, CreateLibraryItemRequest, CreateLibraryItemResponse, CreateLibraryReleaseRequest, CreateLibraryReleaseResponse, CreateSourceRequest, CreateSourceResponse, GetGameResponse, GetLibraryItemResponse, ListAssetsResponse, ListGamesResponse, ListLibraryFilesResponse, ListLibraryItemsResponse, ListSourceEntriesResponse, ListSourcesResponse, RefreshSourceResponse, ResolveLibraryFileResponse, UpdateLibraryDlcRequest, UpdateLibraryDlcResponse, UpdateLibraryItemRequest, UpdateLibraryItemResponse, UpdateLibraryReleaseRequest, UpdateLibraryReleaseResponse, UpdateSourceEntryRequest, UpdateSourceEntryResponse, UpdateSourceRequest, UpdateSourceResponse
from gamer_shared.core.services import Service
from gamer_shared.http.internal_transport import InternalTransport
from pydantic import TypeAdapter


class GamesClient:
    def __init__(self, transport: InternalTransport) -> None:
        self.transport = transport


    async def list_games(self, *, on_behalf_of: str | None = None) -> ListGamesResponse:
        """``GET /api/games``: Stub for `GET /games`.

Client API: Game search
Client API: Game search as the user types, for picking the game a source entry belongs to
        """

        response = await self.transport.get(Service.GAMES_API, "/api/games", on_behalf_of=on_behalf_of)

        return ListGamesResponse.model_validate(response.json())


    async def get_game(self, game_id: str, *, on_behalf_of: str | None = None) -> GetGameResponse:
        """``GET /api/games/{game_id}``: Stub for `GET /games/{game_id}`.

Client API: Game metadata
        """

        response = await self.transport.get(Service.GAMES_API, f"/api/games/{game_id}", on_behalf_of=on_behalf_of)

        return GetGameResponse.model_validate(response.json())


    async def list_sources(self, *, on_behalf_of: str | None = None) -> ListSourcesResponse:
        """``GET /api/sources``: Stub for `GET /sources`.

Client API: List game sources with their status
        """

        response = await self.transport.get(Service.GAMES_API, "/api/sources", on_behalf_of=on_behalf_of)

        return ListSourcesResponse.model_validate(response.json())


    async def create_source(self, body: CreateSourceRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateSourceResponse:
        """``POST /api/sources``: Stub for `POST /sources`.

Client API: Add game source from a feed or an uploaded catalog file in a supported format, a link or a torrent
Client API: Recognise the format of a feed or uploaded file from its content, and reject one in no supported format with the list of supported formats
Client API: Report how many entries a new source has, and how many are matched, need review or are unresolved
        """

        response = await self.transport.post(Service.GAMES_API, "/api/sources", json=TypeAdapter(CreateSourceRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateSourceResponse.model_validate(response.json())


    async def list_source_entries(self, *, on_behalf_of: str | None = None) -> ListSourceEntriesResponse:
        """``GET /api/sources/entries``: Stub for `GET /sources/entries`.

Client API: Search the entries of all game sources
Client API: Search the entries of one game source
Client API: Filter source entries by match status
Client API: List available sources for a game
Client API: List available sources for an update or a DLC of a game
        """

        response = await self.transport.get(Service.GAMES_API, "/api/sources/entries", on_behalf_of=on_behalf_of)

        return ListSourceEntriesResponse.model_validate(response.json())


    async def update_source_entry(self, entry_id: str, body: UpdateSourceEntryRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateSourceEntryResponse:
        """``PATCH /api/sources/entries/{entry_id}``: Stub for `PATCH /sources/entries/{entry_id}`.

Client API: Correct the game or content type matched to a source entry
Client API: Confirm that a match that needs review is right, so a refresh does not change it
        """

        response = await self.transport.patch(Service.GAMES_API, f"/api/sources/entries/{entry_id}", json=TypeAdapter(UpdateSourceEntryRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateSourceEntryResponse.model_validate(response.json())


    async def update_source(self, source_id: str, body: UpdateSourceRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateSourceResponse:
        """``PATCH /api/sources/{source_id}``: Stub for `PATCH /sources/{source_id}`.

Client API: Disable / enable a game source
Client API: Change the name, address or catalog file of a game source, and read its entries again when the address or file changed
        """

        response = await self.transport.patch(Service.GAMES_API, f"/api/sources/{source_id}", json=TypeAdapter(UpdateSourceRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateSourceResponse.model_validate(response.json())


    async def delete_source(self, source_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/sources/{source_id}``: Stub for `DELETE /sources/{source_id}`.

Client API: Delete game source catalogs
        """

        await self.transport.delete(Service.GAMES_API, f"/api/sources/{source_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def refresh_source(self, source_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> RefreshSourceResponse:
        """``POST /api/sources/{source_id}/refresh``: Stub for `POST /sources/{source_id}/refresh`.

Client API: Refresh a game source
Client API: Mark an entry as needing review when its game came from a weak title comparison or its content type was guessed from its name
Client API: Index an entry that the format gives no file list for as an unlisted pack, with its links and without files
        """

        response = await self.transport.post(Service.GAMES_API, f"/api/sources/{source_id}/refresh", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return RefreshSourceResponse.model_validate(response.json())


    async def list_library_items(self, *, on_behalf_of: str | None = None) -> ListLibraryItemsResponse:
        """``GET /api/library``: Stub for `GET /library`.

Client API: List and search games
        """

        response = await self.transport.get(Service.GAMES_API, "/api/library", on_behalf_of=on_behalf_of)

        return ListLibraryItemsResponse.model_validate(response.json())


    async def create_library_item(self, body: CreateLibraryItemRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateLibraryItemResponse:
        """``POST /api/library``: Stub for `POST /library`.

Client API: Game addition, which adds the game to the library with its first release
Client API: Fill the executable path of the first release of a PC game when the data of its store names the executable, and leave it empty otherwise
        """

        response = await self.transport.post(Service.GAMES_API, "/api/library", json=TypeAdapter(CreateLibraryItemRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateLibraryItemResponse.model_validate(response.json())


    async def list_library_files(self, *, on_behalf_of: str | None = None) -> ListLibraryFilesResponse:
        """``GET /api/library/files``: Stub for `GET /library/files`.

Arcade API: List the files a session launches for the library item given in the query, with their sizes, relative paths and roles for the session WebDAV, which are the files of the release named in the query, or of the preferred or most recently added release when the query names none, the compatible DLC and a generated playlist for a multi-disc game
Arcade API: Get the ROM facts of the release with its files, which are the file name the emulator loads and the title identifier, save identifier, features and game identifiers that Sigil read from that file, to pass them on to the Saves API when a save slot is checked out. The Saves API does not call the Games API, so every caller passes these facts on
        """

        response = await self.transport.get(Service.GAMES_API, "/api/library/files", on_behalf_of=on_behalf_of)

        return ListLibraryFilesResponse.model_validate(response.json())


    async def get_library_item(self, item_id: str, *, on_behalf_of: str | None = None) -> GetLibraryItemResponse:
        """``GET /api/library/{item_id}``: Stub for `GET /library/{item_id}`.

Client API: Game library details with every release and DLC, their files, identification, warnings and addition progress
Arcade API: Get a game's library details, to confirm that the user has the game and to read its platform for the Arcade API's own check that a session's games are on one platform
Arcade API: Get release type and store IDs of a PC game
Arcade API: Check release availability for a game added during a session
        """

        response = await self.transport.get(Service.GAMES_API, f"/api/library/{item_id}", on_behalf_of=on_behalf_of)

        return GetLibraryItemResponse.model_validate(response.json())


    async def update_library_item(self, item_id: str, body: UpdateLibraryItemRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateLibraryItemResponse:
        """``PATCH /api/library/{item_id}``: Stub for `PATCH /library/{item_id}`.

Client API: Set or clear the preferred release of a game
        """

        response = await self.transport.patch(Service.GAMES_API, f"/api/library/{item_id}", json=TypeAdapter(UpdateLibraryItemRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateLibraryItemResponse.model_validate(response.json())


    async def delete_library_item(self, item_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/library/{item_id}``: Stub for `DELETE /library/{item_id}`.

Client API: Delete games
        """

        await self.transport.delete(Service.GAMES_API, f"/api/library/{item_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def create_library_release(self, body: CreateLibraryReleaseRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateLibraryReleaseResponse:
        """``POST /api/library/releases``: Stub for `POST /library/releases`.

Client API: Add another release of a game from a source entry, an upload, a torrent or a link
Client API: Fill the executable path of a new PC release when the data of its store names the executable, and leave it empty otherwise
Client API: Add an update to a release, which creates a new release and keeps the release it was added to
Client API: Replace a release of a game, keeping the old release until the new one is ready
        """

        response = await self.transport.post(Service.GAMES_API, "/api/library/releases", json=TypeAdapter(CreateLibraryReleaseRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateLibraryReleaseResponse.model_validate(response.json())


    async def update_library_release(self, release_id: str, body: UpdateLibraryReleaseRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateLibraryReleaseResponse:
        """``PATCH /api/library/releases/{release_id}``: Stub for `PATCH /library/releases/{release_id}`.

Client API: Correct the identification of a release
Client API: Set the executable path of a PC release to one of its files
Client API: Move the storage location of a release
Client API: Dismiss identification warnings of a release
        """

        response = await self.transport.patch(Service.GAMES_API, f"/api/library/releases/{release_id}", json=TypeAdapter(UpdateLibraryReleaseRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateLibraryReleaseResponse.model_validate(response.json())


    async def delete_library_release(self, release_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/library/releases/{release_id}``: Stub for `DELETE /library/releases/{release_id}`.

Client API: Delete a release, and its files when no other release or DLC uses them
        """

        await self.transport.delete(Service.GAMES_API, f"/api/library/releases/{release_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def create_library_dlc(self, body: CreateLibraryDlcRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateLibraryDlcResponse:
        """``POST /api/library/dlc``: Stub for `POST /library/dlc`.

Client API: DLC addition
        """

        response = await self.transport.post(Service.GAMES_API, "/api/library/dlc", json=TypeAdapter(CreateLibraryDlcRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateLibraryDlcResponse.model_validate(response.json())


    async def update_library_dlc(self, dlc_id: str, body: UpdateLibraryDlcRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateLibraryDlcResponse:
        """``PATCH /api/library/dlc/{dlc_id}``: Stub for `PATCH /library/dlc/{dlc_id}`.

Client API: Correct the identification of a DLC
Client API: Move the storage location of a DLC
Client API: Dismiss identification warnings of a DLC
        """

        response = await self.transport.patch(Service.GAMES_API, f"/api/library/dlc/{dlc_id}", json=TypeAdapter(UpdateLibraryDlcRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateLibraryDlcResponse.model_validate(response.json())


    async def delete_library_dlc(self, dlc_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/library/dlc/{dlc_id}``: Stub for `DELETE /library/dlc/{dlc_id}`.

Client API: Delete a DLC of a game
        """

        await self.transport.delete(Service.GAMES_API, f"/api/library/dlc/{dlc_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def resolve_library_file(self, file_id: str, *, on_behalf_of: str | None = None) -> ResolveLibraryFileResponse:
        """``GET /api/library/files/{file_id}/resolve``: Stub for `GET /library/files/{file_id}/resolve`.

Client API: Resolve the download link of a file of a release or a DLC, so that a user can download the file
Arcade API: Resolve the download link of a game file, at the moment the session WebDAV reads the file
        """

        response = await self.transport.get(Service.GAMES_API, f"/api/library/files/{file_id}/resolve", on_behalf_of=on_behalf_of)

        return ResolveLibraryFileResponse.model_validate(response.json())


    async def list_assets(self, *, on_behalf_of: str | None = None) -> ListAssetsResponse:
        """``GET /api/assets``: Stub for `GET /assets`.

Client API: Get Platform assets
Client API: Get Game assets
Client API: Get Manufacturer assets
        """

        response = await self.transport.get(Service.GAMES_API, "/api/assets", on_behalf_of=on_behalf_of)

        return ListAssetsResponse.model_validate(response.json())


    async def create_asset(self, body: CreateAssetRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateAssetResponse:
        """``POST /api/assets``: Stub for `POST /assets`.

Client API: Upload game/platform/manufacturer assets
        """

        response = await self.transport.post(Service.GAMES_API, "/api/assets", json=TypeAdapter(CreateAssetRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateAssetResponse.model_validate(response.json())


    async def delete_asset(self, asset_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/assets/{asset_id}``: Stub for `DELETE /assets/{asset_id}`.

Client API: Delete game/platform/manufacturer assets
        """

        await self.transport.delete(Service.GAMES_API, f"/api/assets/{asset_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)
