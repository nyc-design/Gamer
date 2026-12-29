---
node: 23T3MW9QZWR8Z6FWTW8CJT1GN4
hint: services/backend/arcade_api
---
# arcade-api-tasks

## Client API

### Arcades Route
- [x] Show list of available arcades - GET /arcades
- [x] Delete an arcade - DELETE /arcades/{arcade_id}
- [x] give arcade enrollment code - POST /arcades/enrollment-codes

### Sessions Route
- [x] Start session - POST /sessions
- [x] List the user's sessions - GET /sessions
- [x] Check session status, including recovering or removing a stale or failed session - GET /sessions/{session_id}
- [x] Show save version result upon session end - GET /sessions/{session_id}
- [x] Show Punktfunk connection details - GET /sessions/{session_id}
- [x] End session - POST /sessions/{session_id}/stop
- [x] Allow configuration change during session - PATCH /sessions/{session_id}/configurations
- [x] Show status of configuration change during session - GET /sessions/{session_id}
- [x] Add game, save slot, or tool during session - POST /sessions/{session_id}/additions
- [x] Show status of additions to session - GET /sessions/{session_id}
- [x] Initiate action - POST /sessions/{session_id}/actions
- [x] Show status of actions - GET /sessions/{session_id}/actions
- [x] Choose the executable of a PC game when installation finds several - PUT /sessions/{session_id}/executable

### Emulators Route
- [x] Add emulator release - POST /emulators/{emulator_id}/releases
- [x] Delete emulator release - DELETE /emulators/{emulator_id}/releases/{release_id}
- [x] List emulators - GET /emulators
- [x] Get emulator details and releases - GET /emulators/{emulator_id}

### Firmware Route
- [x] List required and added firmware files - GET /firmware
- [x] Add firmware file - POST /firmware
- [x] Delete firmware file - DELETE /firmware/{firmware_id}

### Tools Route
- [x] Add tools - POST /tools
- [x] Modify tool settings - PATCH /tools/{tool_id}
- [x] List tools - GET /tools
- [x] Show tool details and releases - GET /tools/{tool_id}
- [x] Delete tools - DELETE /tools/{tool_id}
- [x] Add tool release - POST /tools/{tool_id}/releases
- [x] Delete tool release - DELETE /tools/{tool_id}/releases/{release_id}

### Configurations Route
- [x] Create new controller mapping - POST /configurations
- [x] List available controls for controller mappings - GET /configurations/controls
- [x] Modify controller mapping - PATCH /configurations/{configuration_id}
- [x] List controller mappings - GET /configurations
- [x] Show controller mapping details - GET /configurations/{configuration_id}
- [x] Delete controller mapping - DELETE /configurations/{configuration_id}
- [x] Create new emulator configuration - POST /configurations
- [x] Modify emulator configuration - PATCH /configurations/{configuration_id}
- [x] List emulator configurations for emulator - GET /configurations
- [x] Show emulator configuration details - GET /configurations/{configuration_id}
- [x] Delete emulator configuration - DELETE /configurations/{configuration_id}
- [x] Create new hotkey profile - POST /configurations
- [x] Modify hotkey profile - PATCH /configurations/{configuration_id}
- [x] List available actions for hotkeys - GET /configurations/hotkey-actions
- [x] List hotkey profiles - GET /configurations
- [x] Show hotkey profile details - GET /configurations/{configuration_id}
- [x] Delete hotkey profile - DELETE /configurations/{configuration_id}
- [x] List shader presets - GET /configurations

## Arcade Agent

### Arcades Route
- [x] Enrollment code validation and registration info return - POST /arcades/enroll

### Commands Route
- [x] Claim commands - POST /arcades/{arcade_id}/commands/claim
- [x] Report commands progress and results - POST /arcades/{arcade_id}/commands/{command_id}/markers
- [x] Report tailnet address - POST /arcades/{arcade_id}/commands/{command_id}/markers
- [x] Report that a command finished - POST /arcades/{arcade_id}/commands/{command_id}/finished

## rclone through WebDAV

### WebDAV Route
- [x] WebDAV PROPFIND - PROPFIND /webdav/{session_id}/{path}
- [x] WebDAV read files - GET /webdav/{session_id}/{path} and HEAD /webdav/{session_id}/{path}
- [x] WebDAV write files - PUT /webdav/{session_id}/{path}
- [x] WebDAV rename files in save folders - MOVE /webdav/{session_id}/{path}
- [x] WebDAV delete files in save folders - DELETE /webdav/{session_id}/{path}
- [x] WebDAV create folders in save folders - MKCOL /webdav/{session_id}/{path}


# Endpoints

## Arcades Route
- [ ] GET /arcades
- [ ] POST /arcades/enrollment-codes
- [ ] POST /arcades/enroll
- [ ] DELETE /arcades/{arcade_id}

## Commands Route
- [ ] POST /arcades/{arcade_id}/commands/claim
- [ ] POST /arcades/{arcade_id}/commands/{command_id}/markers
- [ ] POST /arcades/{arcade_id}/commands/{command_id}/finished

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

## WebDAV Route
- [ ] PROPFIND /webdav/{session_id}/{path}
- [ ] GET /webdav/{session_id}/{path}
- [ ] HEAD /webdav/{session_id}/{path}
- [ ] PUT /webdav/{session_id}/{path}
- [ ] MOVE /webdav/{session_id}/{path}
- [ ] DELETE /webdav/{session_id}/{path}
- [ ] MKCOL /webdav/{session_id}/{path}
