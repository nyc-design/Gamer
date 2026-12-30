---
node: 6PY4YWDX5P9AS2HDZCEQTXYEPV
hint: services/backend/saves_api
---
# saves-api-capabilities

## Client API

### Saves Route
- CAP(Client API, #Saves: GET /slots, #SaveSlot): List save slots for a game, with current version and checkout status
- CAP(Client API, #Saves: GET /slots/{slot_id}, #SaveSlot): Show save slot details
- CAP(Client API, #Saves: POST /slots, #SaveSlot): Create an empty save slot
- CAP(Client API, #Saves: POST /slots, #SaveSlot, #SaveVersion): Create a save slot from imported save file
- CAP(Client API, #Saves: POST /slots, #SaveSlot, #SaveVersion): Create a save slot from an existing save version
- CAP(Client API, #Saves: PATCH /slots/{slot_id}, #SaveSlot): Rename a save slot
- CAP(Client API, #Saves: DELETE /slots/{slot_id}, #SaveSlot, #SaveVersion): Delete a save slot with its versions and branches (blocked while checked out)
- CAP(Client API, #Saves: GET /versions, #SaveVersion): List save versions and branches for a save slot
- CAP(Client API, #Saves: PATCH /slots/{slot_id}, #SaveSlot, #SaveVersion): Set the current save version of a save slot (restore an older version or promote a branch)
- CAP(Client API, #Saves: PATCH /slots/{slot_id}, #SaveSlot, #SaveVersion): End a branch
- CAP(Client API, #Saves: PUT /versions/{version_id}/pin, #SaveVersion): Pin / unpin a save version
- CAP(Client API, #Saves: GET /versions/{version_id}/export, #SaveVersion): Download a save version in a chosen format
- CAP(Client API, #Saves: POST /slots/{slot_id}/versions, #SaveSlot, #SaveVersion): Upload a save version to a save slot
- CAP(Client API, #Saves: GET /versions/{version_id}, #SaveVersion): Show save slot result after a session (new version or branch)

### Captures Route
- CAP(Client API, #Captures: GET /captures, #Capture): List captures for a game / save slot
- CAP(Client API, #Captures: GET /captures/{capture_id}/download, #Capture): View / download a capture
- CAP(Client API, #Captures: PATCH /captures/{capture_id}, #Capture): Edit a capture
- CAP(Client API, #Captures: DELETE /captures/{capture_id}, #Capture): Delete a capture

## Arcade API

### Saves Route
- CAP(Arcade API, #Saves: POST /slots/{slot_id}/checkout, #SaveSlot, #SaveLease, #SaveVersion): Check out save slot (save files, lease and base version)
- CAP(Arcade API, #Saves: POST /slots/{slot_id}/versions, #SaveSlot, #SaveVersion, #SaveLease): Update save slot with the session's save files (new version or branch, lease released, safe to retry)
- CAP(Arcade API, #Saves: DELETE /slots/{slot_id}/checkout/{lease_id}, #SaveLease): Release a checked out save slot that was not used
- CAP(Arcade API, #Saves: GET /slots/{slot_id}/checkout/{lease_id}, #SaveLease): Check whether an earlier save slot update was recorded

### Captures Route
- CAP(Arcade API, #Captures: POST /captures, #Capture): Add a capture for the session's save slot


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
