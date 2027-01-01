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
- CAP(Client API, #Saves: GET /versions, #SaveVersion): List the save versions of a save slot with the parent and the branch of each, or only the versions of the branch given in the query
- CAP(Client API, #Saves: GET /branches, #SaveVersion, #SaveSlot): List the branches of the save slot given in the query, each with its identifier, its latest version, the version it split off after, whether it is ended and whether the slot is pinned to it. A branch is not stored: it is the versions that carry its identifier plus the versions they grew out of
- CAP(Client API, #Saves: PATCH /slots/{slot_id}, #SaveSlot): Pin a save slot to another branch, named by its branch identifier. A slot is pinned to a whole branch and never to an older version of one, so its current version is always the latest version of the pinned branch
- CAP(Client API, #Saves: POST /versions/{version_id}/restore, #SaveVersion): Restore an older version as a new branch. The Saves API makes a copy of the version with a new identifier and the same parent, and the copy is the first version of the new branch, so the branch the version came from keeps every version
- CAP(Client API, #Saves: POST /versions/{version_id}/restore, #SaveSlot): Reject restoring a version while its slot is checked out
- CAP(Client API, #Saves: DELETE /branches/{branch_id}, #SaveVersion): End a branch, which hides it, by marking the version the branch is named after as ended
- CAP(Client API, #Saves: PUT /versions/{version_id}/keep, #SaveVersion): Keep a save version, so automatic pruning skips it, or stop keeping it
- CAP(Client API, #Saves: POST /slots/{slot_id}/saves, #SaveVersion, #SaveSlot): Upload a save to a slot, with no lease. The Saves API adds it as the next version of the branch the slot is pinned to, and the slot stays pinned to that branch
- CAP(Client API, #Saves: POST /slots/{slot_id}/saves, #SaveSlot): Reject an upload with no lease while the slot is checked out
- CAP(Client API, #Saves: PATCH /slots/{slot_id}, #SaveSlot): Reject a change of the pinned branch or version while the slot is checked out
- CAP(Client API, #Saves: DELETE /branches/{branch_id}, #SaveSlot): Reject ending a branch while its slot is checked out
- CAP(Client API, #Saves: GET /versions/{version_id}/export, #SaveVersion): Download a save version in a chosen format

### Captures Route
- CAP(Client API, #Captures: GET /captures, #Capture): List captures for a game / save slot
- CAP(Client API, #Captures: GET /captures/{capture_id}/resolve, #Capture): View / download a capture
- CAP(Client API, #Captures: PATCH /captures/{capture_id}, #Capture): Rename a capture or change its caption
- CAP(Client API, #Captures: DELETE /captures/{capture_id}, #Capture): Delete a capture

## Arcade API

### Saves Route
- CAP(Arcade API, #Saves: POST /slots/{slot_id}/checkout, #SaveSlot, #SaveLease, #SaveVersion): Check out save slot, which is refused while another lease on the slot is active (the list of save files with their identifiers, relative paths and sizes, the lease and the base version)
- CAP(Arcade API, #Saves: GET /versions/files/{file_id}/resolve, #SaveVersion): Resolve the download link of one save file of a checked out version, at the moment the session WebDAV reads the file
- CAP(Arcade API, #Saves: POST /slots/{slot_id}/saves, #SaveSlot, #SaveVersion, #SaveLease): Save the session's files under its lease, without naming a parent version. The first save of a lease follows the version that was checked out, and each later save follows the lease's previous save. The lease stays active, so a session can save many times, and the answer has the new version with its branch, which the session shows as its save result
- CAP(Arcade API, #Saves: POST /slots/{slot_id}/saves, #SaveVersion, #SaveLease): Make no new version when the files are identical to the lease's previous save, so a repeated call is harmless
- CAP(Arcade API, #Saves: POST /slots/{slot_id}/saves, #SaveSlot, #SaveVersion, #SaveLease): Accept a save under a lease that has expired. When the slot's current version is no longer the save's parent, the save starts a side branch and the slot stays pinned where it is
- CAP(Arcade API, #Saves: POST /slots/{slot_id}/saves, #SaveVersion): Give each new version its branch identifier once, when it is created: the branch of its parent when it is the parent's first child, and its own identifier when it is a later child or has no parent
- CAP(Arcade API, #Saves: DELETE /checkouts/{lease_id}, #SaveLease): Release the lease of a checked out save slot, when the session ends or when the slot was not used. Saving never releases it
- CAP(Arcade API, #Saves: GET /checkouts/{lease_id}, #SaveLease, #SaveVersion): Show a lease: whether it is still active, when it expires and the last version saved under it
- CAP(Arcade API, #Saves: PUT /checkouts/{lease_id}/expiry, #SaveLease): Renew a lease before it expires, so a long session keeps its slot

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
- [ ] POST /slots/{slot_id}/saves
- [ ] GET /checkouts/{lease_id}
- [ ] PUT /checkouts/{lease_id}/expiry
- [ ] DELETE /checkouts/{lease_id}
- [ ] GET /branches
- [ ] DELETE /branches/{branch_id}
- [ ] GET /versions
- [ ] GET /versions/files/{file_id}/resolve
- [ ] PUT /versions/{version_id}/keep
- [ ] POST /versions/{version_id}/restore
- [ ] GET /versions/{version_id}/export

## Captures Route
- [ ] GET /captures
- [ ] POST /captures
- [ ] GET /captures/{capture_id}/resolve
- [ ] PATCH /captures/{capture_id}
- [ ] DELETE /captures/{capture_id}
