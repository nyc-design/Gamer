---
node: 6PY4YWDX5P9AS2HDZCEQTXYEPV
hint: services/backend/saves_api
---
# saves-api-tasks

## Client API
- [ ] List save slots for a game, with current version and checkout status
- [ ] Create an empty save slot
- [ ] Create a save slot from imported save files
- [ ] Create a save slot from an existing save version
- [ ] Rename a save slot
- [ ] Delete a save slot with its versions and branches (blocked while checked out)
- [ ] List save versions and branches for a save slot
- [ ] Set the current save version of a save slot (restore an older version or promote a branch)
- [ ] End a branch
- [ ] Pin / unpin a save version
- [ ] Download a save version in a chosen format
- [ ] Show save slot result after a session (new version or branch)
- [ ] List captures for a game / save slot
- [ ] View / download a capture
- [ ] Edit a capture
- [ ] Delete a capture

## Arcade API
- [ ] Check out save slot (save files, lease and base version)
- [ ] Update save slot with the session's save files (new version or branch, lease released, safe to retry)
- [ ] Release a checked out save slot that was not used
- [ ] Check whether an earlier save slot update was recorded
- [ ] Add a capture for the session's save slot
