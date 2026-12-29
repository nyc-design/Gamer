---
node: 6D7NX8CSA97XNV0CEN478MSA0E
hint: services/backend/games_api
---
# games-api-tasks

## Client API

### Games Route
- [x] Game search - GET /games
- [x] Game metadata - GET /games/{game_id}

### Sources Route
- [x] Add game source - POST /sources
- [x] List game sources with their status - GET /sources
- [x] Refresh a game source - POST /sources/{source_id}/refresh
- [x] Disable / enable a game source - PATCH /sources/{source_id}
- [x] Delete game source catalogs - DELETE /sources/{source_id}
- [x] Search game sources - GET /sources/entries
- [x] List available sources for a game - GET /sources/entries
- [x] Correct the game or content type matched to a source entry - PATCH /sources/entries/{entry_id}
- [x] List available sources for a DLC / update - GET /sources/entries

### Library Route
- [x] Game addition - POST /library
- [x] Replace the release of a game - POST /library
- [x] Game addition progress / status (including hash validation) - GET /library/{item_id}
- [x] DLC / update addition - POST /library
- [x] DLC / update progress / status (including hash validation) - GET /library/{item_id}
- [x] List DLC / update details for a game - GET /library
- [x] Delete a DLC / update for a game - DELETE /library/{item_id}
- [x] Retag / modify a DLC / update identification - PATCH /library/{item_id}
- [x] Move game storage location - PATCH /library/{item_id}
- [x] Move DLC / update storage location - PATCH /library/{item_id}
- [x] Dismiss hash validation warnings for games and DLC / updates - PATCH /library/{item_id}
- [x] List and search games - GET /library
- [x] Delete games - DELETE /library/{item_id}
- [x] Game library details - GET /library/{item_id}

### Assets Route
- [x] Get Platform assets - GET /assets
- [x] Get Game assets - GET /assets
- [x] Get Manufacturer assets - GET /assets
- [x] Upload game/platform/manufacturer assets - POST /assets
- [x] Delete game/platform/manufacturer assets - DELETE /assets/{asset_id}

## Arcade API

### Library Route
- [x] Check that a user has the requested games and that they are on one platform - GET /library
- [x] Get release type and store IDs of a PC game - GET /library/{item_id}
- [x] Check release availability for a game added during a session - GET /library/{item_id}
- [x] List game files with sizes for the session WebDAV - GET /library/{item_id}/files
- [x] resolve game file urls - GET /library/{item_id}/files/{file_id}/resolve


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
