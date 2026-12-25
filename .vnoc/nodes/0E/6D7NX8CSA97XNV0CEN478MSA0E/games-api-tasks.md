---
node: 6D7NX8CSA97XNV0CEN478MSA0E
hint: services/backend/games_api
---
# games-api-tasks

## Client API
- [x] Game search - GET /games
- [x] Game metadata - GET /games metadata
- [x] Add game source - POST /catalogs
- [x] Delete game source catalogs - DELETE /catalogs
- [x] Search game sources - GET /sources
- [x] List avaiable sources for a game - GET /sources
- [x] Game addition - POST /library
- [x] Game addition progress / status (including hash validation) - GET /library
- [x] List available sources for a DLC / update - GET /sources
- [x] DLC / update addition - POST /library
- [x] DLC / update progress / status (including hash validation) - GET /library
- [x] List DLC / update details for a game - GET /library
- [x] Delete a DLC / update for a game - DELETE /library
- [x] Retag / modify a DLC / update identification - PATCH /library
- [x] Move game storage location - PATCH /library
- [x] Move DLC / update storage location - PATCH /library
- [x] Dismiss hash validation warnings for games and DLC / updates - PATCH /library
- [x] List and search games - GET /library
- [x] Delete games - DELETE /library
- [x] Game library details - GET /library
- [x] Get Platform assets - GET /assets
- [x] Get Game assets - GET /assets
- [x] Get Manufacturer assets - GET /assets
- [x] Upload game/platform/manufacturer assets - POST /assets

## Arcade API
- [x] reolve game file urls


# Endpoints

## Games Route
- [ ] GET /games
- [ ] GET /games/{item_id}
- [ ] GET /games/{item_id}/metadata
- [ ] GET /games/{item_id}/download

## Catalogs Route
- [ ] POST /catalogs
- [ ] DELETE /catalogs/{catalog_id}
- [ ] GET /catalogs/sources

## Library Route
- [ ] POST /library
- [ ] GET /library/{item_id}
- [ ] DELETE /library/{item_id}
- [ ] PATCH /library/{item_id}
- [ ] GET /library

## Assets Route
- [ ] GET /assets
- [ ] GET /assets/{asset_id}
- [ ] POST /assets
- [ ] PATCH /assets/{asset_id}
- [ ] DELETE /assets/{asset_id}


