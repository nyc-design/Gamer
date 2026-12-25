---
node: 23T3MW9QZWR8Z6FWTW8CJT1GN4
hint: services/backend/arcade_api
---
# arcade-api-tasks

## Client API
- [x] Show list of available arcades - GET /arcade
- [x] Delete an arcade - DELETE /arcade
- [x] Start session - POST /arcade sessions
- [x] Check session status, including recovering or removing a stale or failed session - GET /arcade sessions
- [x] Show save version result upon session end - GET /arcade sessions
- [x] Show Punktfunk connection details - GET /arcades sessions
- [x] Allow configuration change during session - PATCH /arcade sessions
- [x] Show status of configuration change during session - PATCH /arcade sessions
- [x] give arcade enrollment code - POST /arcades
- [x] Initiate action - POST /arcades sessions
- [ ] Add tools
- [ ] Modify tool settings
- [ ] List tools
- [ ] Show tool details
- [ ] Delete tools
- [ ] Add emulator release
- [ ] Delete emulator release
- [ ] List emulators
- [ ] Get emulator details and releases
- [ ] Create new controller mapping
- [ ] List availabe controls for controller mappings
- [ ] Modify controller mapping
- [ ] List controller mappings
- [ ] Show controller mapping details
- [ ] Delete controller mapping
- [ ] Create new emulator configuration
- [ ] Modify emulator configuration
- [ ] List emulator configurations for emulator
- [ ] Delete emulator configuration
- [ ] Create new hotkey profile
- [ ] Modify hotkey profile
- [ ] List avaiable actions for hotkeys
- [ ] List hotkey profiles
- [ ] Delete hotkey profile

## Arcade Agent
- [x] Claim commands - GET /commands
- [x] Report commands results - POST /commands/results
- [x] Report tailnet address - POST /commands/results
- [x] Enrollment code validation and registration info return - POST /commands/results

## rclone through WebDAV
- [x] WebDAV PROPFIND - PROPFIND /webdav
- [x] WebDAV read files - GET /webdav
- [x] WebDAV write files - POST /webdav

# Endpoints

## Arcades Route
- [ ] GET /arcades
- [ ] GET /arcades/{arcade_id}
- [ ] POST /arcades
- [ ] DELETE /arcades/{arcade_id}
- [ ] POST /arcades/{arcade_id}/sessions
- [ ] GET /arcades/{arcade_id}/sessions/{session_id}
- [ ] PATCH /arcades/{arcade_id}/sessions/{session_id}
- [ ] POST /arcades/{arcade_id}/sessions/{session_id}


## Commands Route
- [ ] GET /commands
- [ ] POST /commands/results

## WebDAV Route
- [ ] PROPFIND /webdav
- [ ] GET /webdav
- [ ] POST /webdav
