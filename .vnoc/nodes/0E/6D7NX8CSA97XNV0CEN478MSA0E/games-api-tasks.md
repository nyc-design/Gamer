---
node: 6D7NX8CSA97XNV0CEN478MSA0E
hint: services/backend/games_api
---
# games-api-tasks

## Client API

### Games Route
- CAP(Client API, #Games: GET /games, #Game): Game search
- CAP(Client API, #Games: GET /games/{game_id}, #Game): Game metadata

### Sources Route
- CAP(Client API, #Sources: POST /sources, #Source): Add game source
- CAP(Client API, #Sources: GET /sources, #Source): List game sources with their status
- CAP(Client API, #Sources: POST /sources/{source_id}/refresh, #Source, #SourceEntry): Refresh a game source
- CAP(Client API, #Sources: PATCH /sources/{source_id}, #Source): Disable / enable a game source
- CAP(Client API, #Sources: DELETE /sources/{source_id}, #Source): Delete game source catalogs
- CAP(Client API, #Sources: GET /sources/entries, #SourceEntry): Search game sources
- CAP(Client API, #Sources: GET /sources/entries, #SourceEntry): List available sources for a game
- CAP(Client API, #Sources: PATCH /sources/entries/{entry_id}, #SourceEntry): Correct the game or content type matched to a source entry
- CAP(Client API, #Sources: GET /sources/entries, #SourceEntry): List available sources for a DLC / update

### Library Route
- CAP(Client API, #Library: POST /library, #LibraryItem): Game addition
- CAP(Client API, #Library: POST /library, #LibraryItem): Replace the release of a game
- CAP(Client API, #Library: GET /library/{item_id}, #LibraryItem): Game addition progress / status (including hash validation)
- CAP(Client API, #Library: POST /library, #LibraryItem): DLC / update addition
- CAP(Client API, #Library: GET /library/{item_id}, #LibraryItem): DLC / update progress / status (including hash validation)
- CAP(Client API, #Library: GET /library, #LibraryItem): List DLC / update details for a game
- CAP(Client API, #Library: DELETE /library/{item_id}, #LibraryItem): Delete a DLC / update for a game
- CAP(Client API, #Library: PATCH /library/{item_id}, #LibraryItem): Retag / modify a DLC / update identification
- CAP(Client API, #Library: PATCH /library/{item_id}, #LibraryItem): Move game storage location
- CAP(Client API, #Library: PATCH /library/{item_id}, #LibraryItem): Move DLC / update storage location
- CAP(Client API, #Library: PATCH /library/{item_id}, #LibraryItem): Dismiss hash validation warnings for games and DLC / updates
- CAP(Client API, #Library: GET /library, #LibraryItem): List and search games
- CAP(Client API, #Library: DELETE /library/{item_id}, #LibraryItem): Delete games
- CAP(Client API, #Library: GET /library/{item_id}, #LibraryItem): Game library details

### Assets Route
- CAP(Client API, #Assets: GET /assets, #Asset): Get Platform assets
- CAP(Client API, #Assets: GET /assets, #Asset): Get Game assets
- CAP(Client API, #Assets: GET /assets, #Asset): Get Manufacturer assets
- CAP(Client API, #Assets: POST /assets, #Asset): Upload game/platform/manufacturer assets
- CAP(Client API, #Assets: DELETE /assets/{asset_id}, #Asset): Delete game/platform/manufacturer assets

## Arcade API

### Library Route
- CAP(Arcade API, #Library: GET /library, #LibraryItem): Check that a user has the requested games and that they are on one platform
- CAP(Arcade API, #Library: GET /library/{item_id}, #LibraryItem): Get release type and store IDs of a PC game
- CAP(Arcade API, #Library: GET /library/{item_id}, #LibraryItem): Check release availability for a game added during a session
- CAP(Arcade API, #Library: GET /library/{item_id}/files, #LibraryItem): List game files with sizes for the session WebDAV
- CAP(Arcade API, #Library: GET /library/{item_id}/files/{file_id}/resolve, #LibraryItem): resolve game file urls


# Endpoints

## Games Route
- [ ] GET /games
- [ ] GET /games/{game_id}

## Sources Route
- [ ] POST /sources
- [ ] GET /sources
- [ ] GET /sources/entries
- [ ] PATCH /sources/entries/{entry_id}
- [ ] PATCH /sources/{source_id}
- [ ] POST /sources/{source_id}/refresh
- [ ] DELETE /sources/{source_id}

## Library Route
- [ ] POST /library
- [ ] GET /library
- [ ] GET /library/{item_id}
- [ ] PATCH /library/{item_id}
- [ ] DELETE /library/{item_id}
- [ ] GET /library/{item_id}/files
- [ ] GET /library/{item_id}/files/{file_id}/resolve

## Assets Route
- [ ] GET /assets
- [ ] POST /assets
- [ ] DELETE /assets/{asset_id}
