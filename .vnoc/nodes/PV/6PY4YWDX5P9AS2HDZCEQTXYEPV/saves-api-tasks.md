---
node: 6PY4YWDX5P9AS2HDZCEQTXYEPV
hint: services/backend/saves_api
---
# saves-api-tasks

## Client API

### Saves Route
- [x] List save slots for a game, with current version and checkout status - GET /slots
- [x] Show save slot details - GET /slots/{slot_id}
- [x] Create an empty save slot - POST /slots
- [x] Create a save slot from imported save file - POST /slots
- [x] Create a save slot from an existing save version - POST /slots
- [x] Rename a save slot - PATCH /slots/{slot_id}
- [x] Delete a save slot with its versions and branches (blocked while checked out) - DELETE /slots/{slot_id}
- [x] List save versions and branches for a save slot - GET /versions
- [x] Set the current save version of a save slot (restore an older version or promote a branch) - PATCH /slots/{slot_id}
- [x] End a branch - PATCH /slots/{slot_id}
- [x] Pin / unpin a save version - PUT /versions/{version_id}/pin
- [x] Download a save version in a chosen format - GET /versions/{version_id}/export
- [x] Upload a save version to a save slot - POST /slots/{slot_id}/versions
- [x] Show save slot result after a session (new version or branch) - GET /versions/{version_id}

### Captures Route
- [x] List captures for a game / save slot - GET /captures
- [x] View / download a capture - GET /captures/{capture_id}/download
- [x] Edit a capture - PATCH /captures/{capture_id}
- [x] Delete a capture - DELETE /captures/{capture_id}

## Arcade API

### Saves Route
- [x] Check out save slot (save files, lease and base version) - POST /slots/{slot_id}/checkout
- [x] Update save slot with the session's save files (new version or branch, lease released, safe to retry) - POST /slots/{slot_id}/versions
- [x] Release a checked out save slot that was not used - DELETE /slots/{slot_id}/checkout/{lease_id}
- [x] Check whether an earlier save slot update was recorded - GET /slots/{slot_id}/checkout/{lease_id}

### Captures Route
- [x] Add a capture for the session's save slot - POST /captures


# Endpoints

## Saves Route
- [ ] GET /slots
- [ ] POST /slots
- [ ] GET /slots/{slot_id}
- [ ] PATCH /slots/{slot_id}
- [ ] DELETE /slots/{slot_id}
- [ ] POST /slots/{slot_id}/checkout
- [ ] GET /slots/{slot_id}/checkout/{lease_id}
- [ ] DELETE /slots/{slot_id}/checkout/{lease_id}
- [ ] POST /slots/{slot_id}/versions
- [ ] GET /versions
- [ ] GET /versions/{version_id}
- [ ] PUT /versions/{version_id}/pin
- [ ] GET /versions/{version_id}/export

## Captures Route
- [ ] GET /captures
- [ ] POST /captures
- [ ] GET /captures/{capture_id}/download
- [ ] PATCH /captures/{capture_id}
- [ ] DELETE /captures/{capture_id}
