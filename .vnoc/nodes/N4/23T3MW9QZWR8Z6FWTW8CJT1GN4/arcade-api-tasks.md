---
node: 23T3MW9QZWR8Z6FWTW8CJT1GN4
hint: services/backend/arcade_api
---
# arcade-api-tasks

## Client API
- [ ] Show list of available arcades - GET /arcade
- [ ] Delete an arcade - DELETE /arcade
- [ ] Start session - POST /arcade sessions
- [ ] Check session status, including recovering or removing a stale or failed session - GET /arcade sessions
- [ ] Show save version result upon session end - GET /arcade sessions
- [ ] Show Punktfunk connection details - GET /arcades sessions
- [ ] Allow configuration change during session - PATCH /arcade sessions
- [ ] Show status of configuration change during session - PATCH /arcade sessions
- [ ] give arcade enrollment code - POST /arcades
- [ ] Initiate action - POST /arcades sessions

## Arcade Agent
- [ ] Claim commands - GET /commands
- [ ] Report commands results - POST /commands/results
- [ ] Report tailnet address - POST /commands/results
- [ ] Enrollment code validation and registration info return - POST /commands/results

## rclone through WebDAV
- [ ] WebDAV PROPFIND - PROPFIND /webdav
- [ ] WebDAV read files - GET /webdav
- [ ] WebDAV write files - POST /webdav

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
