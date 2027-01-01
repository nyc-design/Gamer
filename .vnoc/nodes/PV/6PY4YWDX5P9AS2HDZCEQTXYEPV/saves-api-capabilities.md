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
- CAP(Client API, #Saves: POST /slots, #SaveSlot, #SaveVersion): Create a save slot from an uploaded save, which becomes the first version of the branch the slot is pinned to
- CAP(Client API, #Saves: POST /slots, #SaveSlot, #SaveVersion): Create a save slot from the latest version of a branch of another slot, as the start of a new history
- CAP(Client API, #Saves: PATCH /slots/{slot_id}, #SaveSlot): Rename a save slot
- CAP(Client API, #Saves: DELETE /slots/{slot_id}, #SaveSlot, #SaveVersion): Delete a save slot with its versions and branches (blocked while checked out)
- CAP(Client API, #Saves: GET /versions, #SaveVersion): List the save versions of a save slot with the parent of each, or only the versions of one branch
- CAP(Client API, #Saves: GET /branches, #SaveVersion, #SaveSlot): List the branches of the save slot given in the query, worked out from its versions on each request and never stored: a version with no child version is the latest version of a branch. Each branch comes with its latest version, the version it split off after, whether it is ended and whether the slot is pinned to it
- CAP(Client API, #Saves: PATCH /slots/{slot_id}, #SaveSlot, #SaveVersion): Pin a save slot to another branch
- CAP(Client API, #Saves: PATCH /slots/{slot_id}, #SaveSlot, #SaveVersion): Pin a save slot to an older version of its branch, which leaves the newer versions as another branch
- CAP(Client API, #Saves: PUT /versions/{version_id}/ended, #SaveVersion): End a branch, by marking its latest version as ended
- CAP(Client API, #Saves: PUT /versions/{version_id}/keep, #SaveVersion): Keep a save version, so automatic pruning skips it, or stop keeping it
- CAP(Client API, #Saves: POST /versions, #SaveVersion): Upload a save onto an existing branch, as a new version after the latest version of that branch
- CAP(Client API, #Saves: POST /versions, #SaveVersion): Upload a save as a new branch that has no earlier versions
- CAP(Client API, #Saves: POST /versions, #SaveSlot, #SaveVersion): Pin the save slot to the branch of an uploaded save as part of the upload
- CAP(Client API, #Saves: GET /versions/{version_id}/export, #SaveVersion): Download a save version in a chosen format
- CAP(Client API, #Saves: GET /versions/{version_id}, #SaveVersion): Show save slot result after a session (new version or branch)

### Captures Route
- CAP(Client API, #Captures: GET /captures, #Capture): List captures for a game / save slot
- CAP(Client API, #Captures: GET /captures/{capture_id}/resolve, #Capture): View / download a capture
- CAP(Client API, #Captures: PATCH /captures/{capture_id}, #Capture): Rename a capture or change its caption
- CAP(Client API, #Captures: DELETE /captures/{capture_id}, #Capture): Delete a capture

## Arcade API

### Saves Route
- CAP(Arcade API, #Saves: POST /slots/{slot_id}/checkout, #SaveSlot, #SaveLease, #SaveVersion): Check out save slot (the list of save files with their identifiers, relative paths and sizes, the lease and the base version)
- CAP(Arcade API, #Saves: GET /versions/files/{file_id}/resolve, #SaveVersion): Resolve the download link of one save file of a checked out version, at the moment the session WebDAV reads the file
- CAP(Arcade API, #Saves: POST /versions, #SaveSlot, #SaveVersion, #SaveLease): Update save slot with the session's save files (new version or branch, lease released, safe to retry)
- CAP(Arcade API, #Saves: DELETE /checkouts/{lease_id}, #SaveLease): Release a checked out save slot that was not used
- CAP(Arcade API, #Saves: GET /checkouts/{lease_id}, #SaveLease): Check whether an earlier save slot update was recorded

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
- [ ] GET /checkouts/{lease_id}
- [ ] DELETE /checkouts/{lease_id}
- [ ] GET /branches
- [ ] POST /versions
- [ ] GET /versions
- [ ] GET /versions/files/{file_id}/resolve
- [ ] GET /versions/{version_id}
- [ ] PUT /versions/{version_id}/ended
- [ ] PUT /versions/{version_id}/keep
- [ ] GET /versions/{version_id}/export

## Captures Route
- [ ] GET /captures
- [ ] POST /captures
- [ ] GET /captures/{capture_id}/resolve
- [ ] PATCH /captures/{capture_id}
- [ ] DELETE /captures/{capture_id}
