---
node: 10F2EDE142EPK4XC8F8GS44ZHE
hint: services/backend/client_api
---
# client-api-tasks

## Game Search Page
- [x] Game search through games api - GET /games

## Sources Page
- [x] Add a game source or catalog through Games API - POST /sources
- [x] Delete a game source or catalog through Games API - DELETE /sources/{source_id}
- [x] Search all game sources and catalogs through Games API - GET /sources/entries
- [x] List game sources with their status through Games API - GET /sources
- [x] Refresh a game source through Games API - POST /sources/{source_id}/refresh
- [x] Disable / enable a game source through Games API - PATCH /sources/{source_id}
- [x] Correct the game or content type matched to a source entry through Games API - PATCH /sources/entries/{entry_id}

## Game Details Page
- [x] game details, DLC / updates, sources, saves, and statuses through games api + storage api + saves api - GET /games/{game_id}
- [x] game addition or DLC / update addition through ROM upload, torrent magnet, or http link through games api - POST /library
- [x] Replace the release of a game through games api - POST /library
- [x] game addition status through games api - GET /library/{item_id}
- [x] game deletion through games api - DELETE /library/{item_id}
- [x] DLC / update deletion through games api - DELETE /library/{item_id}
- [x] DLC / update addition status through games api - GET /library/{item_id}
- [x] DLC / update modification through games api - PATCH /library/{item_id}
- [x] Move storage location for game or DLC / update through games api - PATCH /library/{item_id}
- [x] Source search broadly or game specific through games API - GET /sources/entries
- [x] Dismiss validation warnings for games and DLC / updates through games api - PATCH /library/{item_id}
- [x] Show game / platform / manufacturer assets through games api - GET /assets
- [x] Upload game / platform / manufacturer assets through games api - POST /assets
- [x] Delete game / platform / manufacturer assets through games api - DELETE /assets/{asset_id}
- [x] Show captures for a game / save slot through saves api - GET /captures
- [x] Download / view capture for a game / save slot through saves api - GET /captures/{capture_id}/download
- [x] Delete capture for a game / save slot through saves api - DELETE /captures/{capture_id}
- [x] Edit capture for a game / save slot through saves api - PATCH /captures/{capture_id}


## Save Slot Modal (from Game Details Page)
- [x] Show save slot details through saves api - GET /saves/slots/{slot_id}
- [x] Show save versions and branches for a save slot through saves api - GET /saves/versions
- [x] Rename a save slot through saves api - PATCH /saves/slots/{slot_id}
- [x] Delete a save slot through saves api - DELETE /saves/slots/{slot_id}
- [x] Set the current save version (restore an older version or promote a branch) through saves api - PATCH /saves/slots/{slot_id}
- [x] End a branch through saves api - PATCH /saves/slots/{slot_id}
- [x] Pin / unpin a save version through saves api - PUT /saves/versions/{version_id}/pin
- [x] Download a save version in a chosen format through saves api - GET /saves/versions/{version_id}/export
- [x] Upload a save version to a save slot through saves api - POST /saves/slots/{slot_id}/versions
- [x] Create a save slot from an existing current or branch version of save slot through saves api - POST /saves/slots


## Save Slot Creation Modal
- [x] Create an empty save slot through saves api - POST /saves/slots
- [x] Create a save slot from uploaded save version through saves api - POST /saves/slots


## Game Library Page
- [x] games lists + search through games api - GET /library
- [x] game deletions through games api - DELETE /library/{item_id}

## Session Builder Page
- [x] Show list of available arcades through arcade api - GET /arcades
- [x] games list + search through games api - GET /library
- [x] saves slots through saves api - GET /saves/slots
- [x] emulators, arcades, tools, and configurations through arcade api - GET /emulators, GET /arcades, GET /tools, GET /configurations
- [x] Show missing firmware for the selected emulator through arcade api - GET /firmware
- [x] session start through arcade api - POST /sessions

## Arcade Management Page
- [x] Show list of arcades with online status through Arcade API - GET /arcades
- [x] request arcade enrollment code from Arcade API - POST /arcades/enrollment-codes
- [x] delete an arcade through the Arcade API - DELETE /arcades/{arcade_id}

## Emulator Page
- [x] List available emulators through arcade api - GET /emulators

## Emulator Details Page
- [x] Show emulator details and releases through arcade api - GET /emulators/{emulator_id}
- [x] Add emulator release through arcade api - POST /emulators/{emulator_id}/releases
- [x] Delete emulator release through arcade api - DELETE /emulators/{emulator_id}/releases/{release_id}
- [x] List required and added firmware files through arcade api - GET /firmware
- [x] Add firmware file through arcade api - POST /firmware
- [x] Delete firmware file through arcade api - DELETE /firmware/{firmware_id}
- [x] List emulator configurations through arcade api - GET /configurations
- [x] List controller mappings through arcade api - GET /configurations
- [x] List available controls for controller mappings through arcade api - GET /configurations/controls
- [x] create emulator configuration through arcade api - POST /configurations
- [x] modify emulator configuration through arcade api - PATCH /configurations/{configuration_id}
- [x] delete emulator configuration through arcade api - DELETE /configurations/{configuration_id}
- [x] create controller mapping through arcade api - POST /configurations
- [x] modify controller mapping through arcade api - PATCH /configurations/{configuration_id}
- [x] delete controller mapping through arcade api - DELETE /configurations/{configuration_id}
- [x] show emulator configuration details through arcade api - GET /configurations/{configuration_id}
- [x] show controller mapping details through arcade api - GET /configurations/{configuration_id}

## Tools Page
- [x] List available tools through arcade api - GET /tools
- [x] Create new tool through arcade api - POST /tools

## Tools Detail Page
- [x] Show tool details and releases through arcade api - GET /tools/{tool_id}
- [x] Add tool release through arcade api - POST /tools/{tool_id}/releases
- [x] Delete tool release through arcade api - DELETE /tools/{tool_id}/releases/{release_id}
- [x] Modify tool settings through arcade api - PATCH /tools/{tool_id}
- [x] Delete tool through arcade api - DELETE /tools/{tool_id}

## Session Management Page
- [x] show session status through Arcade API - GET /sessions/{session_id}
- [x] List the user's sessions through Arcade API - GET /sessions
- [x] Change controls, hotkeys, or shaders during session through Arcade API - PATCH /sessions/{session_id}/configurations
- [x] Add game, save slot, or tool during session through Arcade API - POST /sessions/{session_id}/additions
- [x] Show status of configuration change through Arcade API - GET /sessions/{session_id}
- [x] Show status of additions to session through Arcade API - GET /sessions/{session_id}
- [x] show Punktfunk connection details through Arcade API - GET /sessions/{session_id}
- [x] end session through Arcade API - POST /sessions/{session_id}/stop
- [x] show save slot result through Arcade API + Saves API - GET /sessions/{session_id}, GET /saves/versions/{version_id}
- [x] Initiate action through Arcade API - POST /sessions/{session_id}/actions
- [x] Show status of actions through Arcade API - GET /sessions/{session_id}/actions
- [x] Choose the executable of a PC game when installation finds several through Arcade API - PUT /sessions/{session_id}/executable

## Settings / Account Page
- [x] Show list of connected / not connected providers through Credentials API - GET /providers
- [x] Login to providers through Credentials API - POST /connections
- [x] Show login status while a provider waits for approval through Credentials API - GET /connections/{connection_id}
- [x] Finish a login after the provider sends the user back to the web app through Credentials API - POST /connections/{connection_id}/complete
- [x] Logout from providers through Credentials API - DELETE /connections/{connection_id}
- [ ] User account creation and login
- [x] List settings for user - GET /settings
- [x] Set settings (including defaults for providers) - PATCH /settings
- [x] List hotkey profiles through arcade api - GET /configurations
- [x] List available actions for hotkeys through arcade api - GET /configurations/hotkey-actions
- [x] Show hotkey profile details through arcade api - GET /configurations/{configuration_id}
- [x] Create hotkey profile through arcade api - POST /configurations
- [x] Modify hotkey profile through arcade api - PATCH /configurations/{configuration_id}
- [x] Delete hotkey profile through arcade api - DELETE /configurations/{configuration_id}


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

## Assets Route
- [ ] GET /assets
- [ ] POST /assets
- [ ] DELETE /assets/{asset_id}

## Saves Route
- [ ] GET /saves/slots
- [ ] POST /saves/slots
- [ ] GET /saves/slots/{slot_id}
- [ ] PATCH /saves/slots/{slot_id}
- [ ] DELETE /saves/slots/{slot_id}
- [ ] POST /saves/slots/{slot_id}/versions
- [ ] GET /saves/versions
- [ ] GET /saves/versions/{version_id}
- [ ] PUT /saves/versions/{version_id}/pin
- [ ] GET /saves/versions/{version_id}/export

## Captures Route
- [ ] GET /captures
- [ ] GET /captures/{capture_id}/download
- [ ] PATCH /captures/{capture_id}
- [ ] DELETE /captures/{capture_id}

## Arcades Route
- [ ] GET /arcades
- [ ] POST /arcades/enrollment-codes
- [ ] DELETE /arcades/{arcade_id}

## Sessions Route
- [ ] POST /sessions
- [ ] GET /sessions
- [ ] GET /sessions/{session_id}
- [ ] POST /sessions/{session_id}/stop
- [ ] PATCH /sessions/{session_id}/configurations
- [ ] POST /sessions/{session_id}/additions
- [ ] POST /sessions/{session_id}/actions
- [ ] GET /sessions/{session_id}/actions
- [ ] PUT /sessions/{session_id}/executable

## Emulators Route
- [ ] GET /emulators
- [ ] GET /emulators/{emulator_id}
- [ ] POST /emulators/{emulator_id}/releases
- [ ] DELETE /emulators/{emulator_id}/releases/{release_id}

## Firmware Route
- [ ] GET /firmware
- [ ] POST /firmware
- [ ] DELETE /firmware/{firmware_id}

## Tools Route
- [ ] GET /tools
- [ ] POST /tools
- [ ] GET /tools/{tool_id}
- [ ] PATCH /tools/{tool_id}
- [ ] DELETE /tools/{tool_id}
- [ ] POST /tools/{tool_id}/releases
- [ ] DELETE /tools/{tool_id}/releases/{release_id}

## Configurations Route
- [ ] GET /configurations
- [ ] POST /configurations
- [ ] GET /configurations/controls
- [ ] GET /configurations/hotkey-actions
- [ ] GET /configurations/{configuration_id}
- [ ] PATCH /configurations/{configuration_id}
- [ ] DELETE /configurations/{configuration_id}

## Connections Route
- [ ] GET /providers
- [ ] POST /connections
- [ ] GET /connections/{connection_id}
- [ ] POST /connections/{connection_id}/complete
- [ ] DELETE /connections/{connection_id}

## Settings Route
- [ ] GET /settings
- [ ] PATCH /settings
