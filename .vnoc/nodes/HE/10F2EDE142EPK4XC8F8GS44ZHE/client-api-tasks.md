---
node: 10F2EDE142EPK4XC8F8GS44ZHE
hint: services/backend/client_api
---
# client-api-tasks

## Game Search Page

### Game Search Page Route
- [x] Game search through games api - GET /search

## Sources Page

### Sources Page Route
- [x] List game sources with their status through Games API - GET /sources
- [x] Add a game source or catalog through Games API - POST /sources
- [x] Delete a game source or catalog through Games API - DELETE /sources/{source_id}
- [x] Search all game sources and catalogs through Games API - GET /sources/entries
- [x] Refresh a game source through Games API - POST /sources/{source_id}/refresh
- [x] Disable / enable a game source through Games API - PUT /sources/{source_id}/enabled
- [x] Correct the game or content type matched to a source entry through Games API - PUT /sources/entries/{entry_id}/match

## Game Details Page

### Game Details Page Route
- [x] game details, DLC / updates, sources, saves, and statuses through games api + storage api + saves api - GET /games/{game_id}
- [x] Show game / platform / manufacturer assets through games api - GET /games/{game_id}
- [x] Show captures for a game / save slot through saves api - GET /games/{game_id}
- [x] game addition or DLC / update addition through ROM upload, torrent magnet, or http link through games api - POST /games/{game_id}/additions
- [x] Replace the release of a game through games api - POST /games/{game_id}/additions
- [x] game addition status through games api - GET /games/{game_id}/additions
- [x] DLC / update addition status through games api - GET /games/{game_id}/additions
- [x] game deletion through games api - DELETE /games/{game_id}/additions/{item_id}
- [x] DLC / update deletion through games api - DELETE /games/{game_id}/additions/{item_id}
- [x] DLC / update modification through games api - PUT /games/{game_id}/additions/{item_id}/identification
- [x] Move storage location for game or DLC / update through games api - POST /games/{game_id}/additions/{item_id}/move
- [x] Dismiss validation warnings for games and DLC / updates through games api - POST /games/{game_id}/additions/{item_id}/dismiss-warnings
- [x] Source search broadly or game specific through games API - GET /games/{game_id}/sources
- [x] Upload game / platform / manufacturer assets through games api - POST /games/{game_id}/assets
- [x] Delete game / platform / manufacturer assets through games api - DELETE /games/{game_id}/assets/{asset_id}
- [x] Download / view capture for a game / save slot through saves api - GET /games/{game_id}/captures/{capture_id}/download
- [x] Edit capture for a game / save slot through saves api - PATCH /games/{game_id}/captures/{capture_id}
- [x] Delete capture for a game / save slot through saves api - DELETE /games/{game_id}/captures/{capture_id}

## Save Slot Modal (from Game Details Page)

### Save Slot Modal Route
- [x] Show save slot details through saves api - GET /save-slots/{slot_id}
- [x] Show save versions and branches for a save slot through saves api - GET /save-slots/{slot_id}
- [x] Rename a save slot through saves api - PUT /save-slots/{slot_id}/name
- [x] Delete a save slot through saves api - DELETE /save-slots/{slot_id}
- [x] Set the current save version (restore an older version or promote a branch) through saves api - PUT /save-slots/{slot_id}/current-version
- [x] End a branch through saves api - DELETE /save-slots/{slot_id}/branches/{version_id}
- [x] Pin / unpin a save version through saves api - PUT /save-slots/{slot_id}/versions/{version_id}/pin
- [x] Download a save version in a chosen format through saves api - GET /save-slots/{slot_id}/versions/{version_id}/download
- [x] Upload a save version to a save slot through saves api - POST /save-slots/{slot_id}/versions
- [x] Create a save slot from an existing current or branch version of save slot through saves api - POST /save-slots/{slot_id}/versions/{version_id}/copy

## Save Slot Creation Modal

### Game Details Page Route
- [x] Create an empty save slot through saves api - POST /games/{game_id}/save-slots
- [x] Create a save slot from uploaded save version through saves api - POST /games/{game_id}/save-slots

## Game Library Page

### Game Library Page Route
- [x] games lists + search through games api - GET /library
- [x] game deletions through games api - DELETE /library/{game_id}

## Session Builder Page

### Session Builder Page Route
- [x] Show list of available arcades through arcade api - GET /session-builder
- [x] games list + search through games api - GET /session-builder/games
- [x] saves slots through saves api - GET /session-builder/choices
- [x] emulators, arcades, tools, and configurations through arcade api - GET /session-builder/choices
- [x] Show missing firmware for the selected emulator through arcade api - GET /session-builder/choices
- [x] session start through arcade api - POST /session-builder/start

## Arcade Management Page

### Arcade Management Page Route
- [x] Show list of arcades with online status through Arcade API - GET /arcades
- [x] request arcade enrollment code from Arcade API - POST /arcades/enrollment-codes
- [x] delete an arcade through the Arcade API - DELETE /arcades/{arcade_id}

## Emulator Page

### Emulator Pages Route
- [x] List available emulators through arcade api - GET /emulators

## Emulator Details Page

### Emulator Pages Route
- [x] Show emulator details and releases through arcade api - GET /emulators/{emulator_id}
- [x] List required and added firmware files through arcade api - GET /emulators/{emulator_id}
- [x] List emulator configurations through arcade api - GET /emulators/{emulator_id}
- [x] List controller mappings through arcade api - GET /emulators/{emulator_id}
- [x] Add emulator release through arcade api - POST /emulators/{emulator_id}/releases
- [x] Delete emulator release through arcade api - DELETE /emulators/{emulator_id}/releases/{release_id}
- [x] Add firmware file through arcade api - POST /emulators/{emulator_id}/firmware
- [x] Delete firmware file through arcade api - DELETE /emulators/{emulator_id}/firmware/{firmware_id}
- [x] create emulator configuration through arcade api - POST /emulators/{emulator_id}/configurations
- [x] show emulator configuration details through arcade api - GET /emulators/{emulator_id}/configurations/{configuration_id}
- [x] modify emulator configuration through arcade api - PATCH /emulators/{emulator_id}/configurations/{configuration_id}
- [x] delete emulator configuration through arcade api - DELETE /emulators/{emulator_id}/configurations/{configuration_id}
- [x] List available controls for controller mappings through arcade api - GET /emulators/{emulator_id}/controls
- [x] create controller mapping through arcade api - POST /emulators/{emulator_id}/controller-mappings
- [x] show controller mapping details through arcade api - GET /emulators/{emulator_id}/controller-mappings/{mapping_id}
- [x] modify controller mapping through arcade api - PATCH /emulators/{emulator_id}/controller-mappings/{mapping_id}
- [x] delete controller mapping through arcade api - DELETE /emulators/{emulator_id}/controller-mappings/{mapping_id}

## Tools Page

### Tools Pages Route
- [x] List available tools through arcade api - GET /tools
- [x] Create new tool through arcade api - POST /tools

## Tools Detail Page

### Tools Pages Route
- [x] Show tool details and releases through arcade api - GET /tools/{tool_id}
- [x] Add tool release through arcade api - POST /tools/{tool_id}/releases
- [x] Delete tool release through arcade api - DELETE /tools/{tool_id}/releases/{release_id}
- [x] Modify tool settings through arcade api - PATCH /tools/{tool_id}
- [x] Delete tool through arcade api - DELETE /tools/{tool_id}

## Session Management Page

### Session Management Page Route
- [x] List the user's sessions through Arcade API - GET /sessions
- [x] show session status through Arcade API - GET /sessions/{session_id}
- [x] Show status of configuration change through Arcade API - GET /sessions/{session_id}
- [x] Show status of additions to session through Arcade API - GET /sessions/{session_id}
- [x] Show status of actions through Arcade API - GET /sessions/{session_id}
- [x] show Punktfunk connection details through Arcade API - GET /sessions/{session_id}
- [x] show save slot result through Arcade API + Saves API - GET /sessions/{session_id}
- [x] Change controls, hotkeys, or shaders during session through Arcade API - PUT /sessions/{session_id}/configurations
- [x] Add game, save slot, or tool during session through Arcade API - POST /sessions/{session_id}/additions
- [x] Initiate action through Arcade API - POST /sessions/{session_id}/actions
- [x] Choose the executable of a PC game when installation finds several through Arcade API - PUT /sessions/{session_id}/executable
- [x] end session through Arcade API - POST /sessions/{session_id}/end

## Settings / Account Page

### Settings / Account Page Route
- [x] List settings for user - GET /settings
- [x] Show list of connected / not connected providers through Credentials API - GET /settings
- [x] List hotkey profiles through arcade api - GET /settings
- [x] Set settings (including defaults for providers) - PATCH /settings
- [x] Login to providers through Credentials API - POST /settings/providers/{provider_id}/login
- [x] Show login status while a provider waits for approval through Credentials API - GET /settings/providers/{provider_id}/login
- [x] Finish a login after the provider sends the user back to the web app through Credentials API - POST /settings/providers/{provider_id}/login/complete
- [x] Logout from providers through Credentials API - POST /settings/providers/{provider_id}/logout
- [x] List available actions for hotkeys through arcade api - GET /settings/hotkey-actions
- [x] Show hotkey profile details through arcade api - GET /settings/hotkey-profiles/{profile_id}
- [x] Create hotkey profile through arcade api - POST /settings/hotkey-profiles
- [x] Modify hotkey profile through arcade api - PATCH /settings/hotkey-profiles/{profile_id}
- [x] Delete hotkey profile through arcade api - DELETE /settings/hotkey-profiles/{profile_id}

### Not mapped yet
- [ ] User account creation and login


# Endpoints

Each route is one page or modal. Its first endpoint loads everything the page shows, and the others are the page's actions.

## Game Search Page Route
- [ ] GET /search

## Sources Page Route
- [ ] GET /sources
- [ ] POST /sources
- [ ] GET /sources/entries
- [ ] PUT /sources/entries/{entry_id}/match
- [ ] POST /sources/{source_id}/refresh
- [ ] PUT /sources/{source_id}/enabled
- [ ] DELETE /sources/{source_id}

## Game Details Page Route
- [ ] GET /games/{game_id}
- [ ] GET /games/{game_id}/sources
- [ ] GET /games/{game_id}/additions
- [ ] POST /games/{game_id}/additions
- [ ] PUT /games/{game_id}/additions/{item_id}/identification
- [ ] POST /games/{game_id}/additions/{item_id}/move
- [ ] POST /games/{game_id}/additions/{item_id}/dismiss-warnings
- [ ] DELETE /games/{game_id}/additions/{item_id}
- [ ] POST /games/{game_id}/assets
- [ ] DELETE /games/{game_id}/assets/{asset_id}
- [ ] GET /games/{game_id}/captures/{capture_id}/download
- [ ] PATCH /games/{game_id}/captures/{capture_id}
- [ ] DELETE /games/{game_id}/captures/{capture_id}
- [ ] POST /games/{game_id}/save-slots

## Save Slot Modal Route
- [ ] GET /save-slots/{slot_id}
- [ ] PUT /save-slots/{slot_id}/name
- [ ] PUT /save-slots/{slot_id}/current-version
- [ ] DELETE /save-slots/{slot_id}/branches/{version_id}
- [ ] POST /save-slots/{slot_id}/versions
- [ ] PUT /save-slots/{slot_id}/versions/{version_id}/pin
- [ ] GET /save-slots/{slot_id}/versions/{version_id}/download
- [ ] POST /save-slots/{slot_id}/versions/{version_id}/copy
- [ ] DELETE /save-slots/{slot_id}

## Game Library Page Route
- [ ] GET /library
- [ ] DELETE /library/{game_id}

## Session Builder Page Route
- [ ] GET /session-builder
- [ ] GET /session-builder/games
- [ ] GET /session-builder/choices
- [ ] POST /session-builder/start

## Arcade Management Page Route
- [ ] GET /arcades
- [ ] POST /arcades/enrollment-codes
- [ ] DELETE /arcades/{arcade_id}

## Emulator Pages Route
- [ ] GET /emulators
- [ ] GET /emulators/{emulator_id}
- [ ] POST /emulators/{emulator_id}/releases
- [ ] DELETE /emulators/{emulator_id}/releases/{release_id}
- [ ] POST /emulators/{emulator_id}/firmware
- [ ] DELETE /emulators/{emulator_id}/firmware/{firmware_id}
- [ ] POST /emulators/{emulator_id}/configurations
- [ ] GET /emulators/{emulator_id}/configurations/{configuration_id}
- [ ] PATCH /emulators/{emulator_id}/configurations/{configuration_id}
- [ ] DELETE /emulators/{emulator_id}/configurations/{configuration_id}
- [ ] GET /emulators/{emulator_id}/controls
- [ ] POST /emulators/{emulator_id}/controller-mappings
- [ ] GET /emulators/{emulator_id}/controller-mappings/{mapping_id}
- [ ] PATCH /emulators/{emulator_id}/controller-mappings/{mapping_id}
- [ ] DELETE /emulators/{emulator_id}/controller-mappings/{mapping_id}

## Tools Pages Route
- [ ] GET /tools
- [ ] POST /tools
- [ ] GET /tools/{tool_id}
- [ ] PATCH /tools/{tool_id}
- [ ] DELETE /tools/{tool_id}
- [ ] POST /tools/{tool_id}/releases
- [ ] DELETE /tools/{tool_id}/releases/{release_id}

## Session Management Page Route
- [ ] GET /sessions
- [ ] GET /sessions/{session_id}
- [ ] PUT /sessions/{session_id}/configurations
- [ ] POST /sessions/{session_id}/additions
- [ ] POST /sessions/{session_id}/actions
- [ ] PUT /sessions/{session_id}/executable
- [ ] POST /sessions/{session_id}/end

## Settings / Account Page Route
- [ ] GET /settings
- [ ] PATCH /settings
- [ ] POST /settings/providers/{provider_id}/login
- [ ] GET /settings/providers/{provider_id}/login
- [ ] POST /settings/providers/{provider_id}/login/complete
- [ ] POST /settings/providers/{provider_id}/logout
- [ ] GET /settings/hotkey-actions
- [ ] POST /settings/hotkey-profiles
- [ ] GET /settings/hotkey-profiles/{profile_id}
- [ ] PATCH /settings/hotkey-profiles/{profile_id}
- [ ] DELETE /settings/hotkey-profiles/{profile_id}
