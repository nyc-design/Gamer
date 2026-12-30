---
node: 23T3MW9QZWR8Z6FWTW8CJT1GN4
hint: services/backend/arcade_api
---
# arcade-api-capabilities

## Client API

### Arcades Route
- CAP(Client API, #Arcades: GET /arcades, #Arcade): Show list of available arcades
- CAP(Client API, #Arcades: DELETE /arcades/{arcade_id}, #Arcade): Delete an arcade
- CAP(Client API, #Arcades: POST /arcades/enrollment-codes, #EnrollmentCode): give arcade enrollment code

### Sessions Route
- CAP(Client API, #Sessions: POST /sessions, #Session, #Command): Start session
- CAP(Client API, #Sessions: GET /sessions, #Session): List the user's sessions
- CAP(Client API, #Sessions: GET /sessions/{session_id}, #Session): Check session status, including recovering or removing a stale or failed session
- CAP(Client API, #Sessions: GET /sessions/{session_id}, #Session): Show save version result upon session end
- CAP(Client API, #Sessions: GET /sessions/{session_id}, #Session): Show Punktfunk connection details
- CAP(Client API, #Sessions: POST /sessions/{session_id}/stop, #Session, #Command): End session
- CAP(Client API, #Sessions: PATCH /sessions/{session_id}/configurations, #Session, #Configuration, #Command): Allow configuration change during session
- CAP(Client API, #Sessions: GET /sessions/{session_id}, #Session, #Command): Show status of configuration change during session
- CAP(Client API, #Sessions: POST /sessions/{session_id}/additions, #Session, #Command): Add game, save slot, or tool during session
- CAP(Client API, #Sessions: GET /sessions/{session_id}, #Session, #Command): Show status of additions to session
- CAP(Client API, #Sessions: POST /sessions/{session_id}/actions, #Session, #Command): Initiate action
- CAP(Client API, #Sessions: GET /sessions/{session_id}/actions, #Session, #Command): Show status of actions
- CAP(Client API, #Sessions: PUT /sessions/{session_id}/executable, #Session): Choose the executable of a PC game when installation finds several

### Emulators Route
- CAP(Client API, #Emulators: POST /emulators/{emulator_id}/releases, #Emulator): Add emulator release
- CAP(Client API, #Emulators: DELETE /emulators/{emulator_id}/releases/{release_id}, #Emulator): Delete emulator release
- CAP(Client API, #Emulators: GET /emulators, #Emulator): List emulators
- CAP(Client API, #Emulators: GET /emulators/{emulator_id}, #Emulator): Get emulator details and releases

### Firmware Route
- CAP(Client API, #Firmware: GET /firmware, #FirmwareFile): List required and added firmware files
- CAP(Client API, #Firmware: POST /firmware, #FirmwareFile): Add firmware file
- CAP(Client API, #Firmware: DELETE /firmware/{firmware_id}, #FirmwareFile): Delete firmware file

### Tools Route
- CAP(Client API, #Tools: POST /tools, #Tool): Add tools
- CAP(Client API, #Tools: PATCH /tools/{tool_id}, #Tool): Modify tool settings
- CAP(Client API, #Tools: GET /tools, #Tool): List tools
- CAP(Client API, #Tools: GET /tools/{tool_id}, #Tool): Show tool details and releases
- CAP(Client API, #Tools: DELETE /tools/{tool_id}, #Tool): Delete tools
- CAP(Client API, #Tools: POST /tools/{tool_id}/releases, #Tool): Add tool release
- CAP(Client API, #Tools: DELETE /tools/{tool_id}/releases/{release_id}, #Tool): Delete tool release

### Configurations Route
- CAP(Client API, #Configurations: POST /configurations, #Configuration): Create new controller mapping
- CAP(Client API, #Configurations: GET /configurations/controls, #Configuration): List available controls for controller mappings
- CAP(Client API, #Configurations: PATCH /configurations/{configuration_id}, #Configuration): Modify controller mapping
- CAP(Client API, #Configurations: GET /configurations, #Configuration): List controller mappings
- CAP(Client API, #Configurations: GET /configurations/{configuration_id}, #Configuration): Show controller mapping details
- CAP(Client API, #Configurations: DELETE /configurations/{configuration_id}, #Configuration): Delete controller mapping
- CAP(Client API, #Configurations: POST /configurations, #Configuration): Create new emulator configuration
- CAP(Client API, #Configurations: PATCH /configurations/{configuration_id}, #Configuration): Modify emulator configuration
- CAP(Client API, #Configurations: GET /configurations, #Configuration): List emulator configurations for emulator
- CAP(Client API, #Configurations: GET /configurations/{configuration_id}, #Configuration): Show emulator configuration details
- CAP(Client API, #Configurations: DELETE /configurations/{configuration_id}, #Configuration): Delete emulator configuration
- CAP(Client API, #Configurations: POST /configurations, #Configuration): Create new hotkey profile
- CAP(Client API, #Configurations: PATCH /configurations/{configuration_id}, #Configuration): Modify hotkey profile
- CAP(Client API, #Configurations: GET /configurations/hotkey-actions, #Emulator, #Tool): List available actions for hotkeys
- CAP(Client API, #Configurations: GET /configurations, #Configuration): List hotkey profiles
- CAP(Client API, #Configurations: GET /configurations/{configuration_id}, #Configuration): Show hotkey profile details
- CAP(Client API, #Configurations: DELETE /configurations/{configuration_id}, #Configuration): Delete hotkey profile
- CAP(Client API, #Configurations: GET /configurations, #Configuration): List shader presets

## Arcade Agent

### Arcades Route
- CAP(Arcade Agent, #Arcades: POST /arcades/enroll, #EnrollmentCode, #Arcade): Enrollment code validation and registration info return

### Commands Route
- CAP(Arcade Agent, #Commands: POST /arcades/{arcade_id}/commands/claim, #Command, #Arcade): Claim commands
- CAP(Arcade Agent, #Commands: POST /arcades/{arcade_id}/commands/{command_id}/markers, #Command): Report commands progress and results
- CAP(Arcade Agent, #Commands: POST /arcades/{arcade_id}/commands/{command_id}/markers, #Command): Report tailnet address
- CAP(Arcade Agent, #Commands: POST /arcades/{arcade_id}/commands/{command_id}/finished, #Command, #Session): Report that a command finished

## rclone through WebDAV

### WebDAV Route
- CAP(rclone through WebDAV, #WebDAV: PROPFIND /webdav/{session_id}/{path}, #Session): WebDAV PROPFIND
- CAP(rclone through WebDAV, #WebDAV: GET /webdav/{session_id}/{path}, #WebDAV: HEAD /webdav/{session_id}/{path}, #Session): WebDAV read files
- CAP(rclone through WebDAV, #WebDAV: PUT /webdav/{session_id}/{path}, #Session): WebDAV write files
- CAP(rclone through WebDAV, #WebDAV: MOVE /webdav/{session_id}/{path}, #Session): WebDAV rename files in save folders
- CAP(rclone through WebDAV, #WebDAV: DELETE /webdav/{session_id}/{path}, #Session): WebDAV delete files in save folders
- CAP(rclone through WebDAV, #WebDAV: MKCOL /webdav/{session_id}/{path}, #Session): WebDAV create folders in save folders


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
