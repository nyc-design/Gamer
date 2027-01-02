---
node: 6PY4YWDX5P9AS2HDZCEQTXYEPV
hint: services/backend/saves_api
---
# saves-api-capabilities

## Client API

### Saves Route
- CAP(Client API, #Saves: GET /slots, #SaveSlot, #SaveVersion): List save slots for a game, with current version, its play time and console clock, and checkout status
- CAP(Client API, #Saves: GET /slots, #SaveSlot): List the save slots of a game with the kind of each, save or save state, so the two are shown apart, and with the emulator a slot requires when its saves load in one emulator only
- CAP(Client API, #Saves: GET /slots/{slot_id}, #SaveSlot): Show save slot details
- CAP(Client API, #Saves: GET /slots/{slot_id}, #SaveSlot): Show the clock settings of a save slot, which are the clock mode, the gap of the paused mode and the console clock set for the next session
- CAP(Client API, #Saves: POST /slots, #SaveSlot): Create an empty save slot, with a clock mode and a console clock for its first session when the user chose them
- CAP(Client API, #Saves: POST /slots, #SaveSlot): Create a save slot for save states, which names the one emulator whose states it holds. A slot keeps its kind and a state slot keeps its emulator, so neither can be changed later
- CAP(Client API, #Saves: POST /slots, #SaveSlot, #SaveVersion): Create a save slot from an uploaded save, which becomes the first version of the branch the slot is pinned to
- CAP(Client API, #Saves: POST /slots, #SaveSlot, #SaveVersion): Create a save slot from the latest version of a branch of another slot, as the start of a new history
- CAP(Client API, #Saves: PATCH /slots/{slot_id}, #SaveSlot): Rename a save slot
- CAP(Client API, #Saves: PATCH /slots/{slot_id}, #SaveSlot): Set how the console clock of a save slot moves between sessions. With real the emulator uses the real clock. With paused the clock stops between sessions, so a session starts at the clock of the version it loads plus a gap the user sets. With running the clock keeps going, so a session starts at that clock plus the real time since the version was saved
- CAP(Client API, #Saves: PATCH /slots/{slot_id}, #SaveSlot): Set the console clock the next session starts at, to begin a playthrough on a chosen date or to jump to one, or remove it
- CAP(Client API, #Saves: DELETE /slots/{slot_id}, #SaveSlot, #SaveVersion): Delete a save slot with its versions and branches (blocked while checked out)
- CAP(Client API, #Saves: GET /versions, #SaveVersion): List the save versions of a save slot with the parent, the branch, the client it came from, the console clock and the play time of each, or only the versions of the branch given in the query
- CAP(Client API, #Saves: GET /slots/{slot_id}, #SaveSlot, #SaveVersion): List the branches of a save slot with its details, each with its identifier, its latest version, the version it split off after, whether it is ended and whether the slot is pinned to it. A branch is not stored: it is the versions that carry its identifier plus the versions they grew out of
- CAP(Client API, #Saves: PATCH /slots/{slot_id}, #SaveSlot): Pin a save slot to another branch, named by its branch identifier. A slot is pinned to a whole branch and never to an older version of one, so its current version is always the latest version of the pinned branch
- CAP(Client API, #Saves: POST /branches, #SaveVersion): Restore the older version named in the request as a new branch. The Saves API makes a copy of the version with a new identifier and the same parent, and the copy is the first version of the new branch, so the branch the version came from keeps every version. The copy names the version it copies, and has its console clock and play time
- CAP(Client API, #Saves: POST /branches, #SaveSlot): Reject restoring a version while its slot is checked out
- CAP(Client API, #Saves: DELETE /branches/{branch_id}, #SaveVersion): End a branch, which hides it, by marking the version the branch is named after as ended
- CAP(Client API, #Saves: PATCH /versions/{version_id}, #SaveVersion): Keep a save version, so automatic pruning skips it, or stop keeping it
- CAP(Client API, #Saves: POST /slots/{slot_id}/saves, #SaveVersion, #SaveSlot): Upload a save to a slot, with no lease, as one raw file or one archive with paths relative to the save root. The Saves API adds it as the next version of the branch the slot is pinned to, and the slot stays pinned to that branch. The request names the client the save came from, and the emulator and the ROM facts when the save is in an emulator's layout
- CAP(Client API, #Saves: POST /slots/{slot_id}/saves, #SaveSlot): Reject an upload with no lease while the slot is checked out
- CAP(Client API, #Saves: PATCH /slots/{slot_id}, #SaveSlot): Reject a change of the pinned branch or version while the slot is checked out
- CAP(Client API, #Saves: DELETE /branches/{branch_id}, #SaveSlot): Reject ending a branch while its slot is checked out
- CAP(Client API, #Saves: GET /versions/{version_id}/export, #SaveVersion): Download a save version as it is stored, or converted for a chosen emulator as one raw file or one archive with paths relative to the save root

### Captures Route
- CAP(Client API, #Captures: GET /captures, #Capture): List captures for a game / save slot
- CAP(Client API, #Captures: GET /captures/{capture_id}/resolve, #Capture): View / download a capture
- CAP(Client API, #Captures: PATCH /captures/{capture_id}, #Capture): Rename a capture or change its caption
- CAP(Client API, #Captures: DELETE /captures/{capture_id}, #Capture): Delete a capture

## Arcade API

### Saves Route
- CAP(Arcade API, #Saves: POST /checkouts, #SaveSlot, #SaveLease, #SaveVersion): Check out the save slot named in the request for an emulator, which is refused while another lease on the slot is active. The request names the emulator, its core and options, the profile where the emulator keeps saves per profile, the ROM facts of the release, which the caller got from the Games API, and whether the client can set the emulator's clock (the lease and when it expires, the version that was checked out, the paths the emulator saves to, and the console clock to start the emulator at, which is left out when the slot uses the real clock)
- CAP(Arcade API, #Saves: POST /checkouts, #SaveSlot, #SaveVersion): Work out the console clock a session starts at. It is the clock the user set for the next session when there is one. Otherwise it is the clock of the checked out version plus the slot's gap (paused), or plus the real time since that version was saved (running)
- CAP(Arcade API, #Saves: POST /checkouts, #SaveSlot): Refuse to check out a slot that requires another emulator than the one the request names, which is so for every save state slot and for a save that cannot be converted
- CAP(Arcade API, #Saves: POST /checkouts, #SaveSlot): Refuse to check out a slot whose clock mode is paused or running for a client that cannot set the emulator's clock, because the game would see the real date
- CAP(Arcade API, #Saves: GET /versions/{version_id}/export, #SaveVersion): Download the version that was checked out as one archive converted for the session's emulator, in which every path is relative to the emulator's save root, as in RomM. The request names the emulator and the ROM facts, and the Saves API converts the version as it sends it, so it stores no converted copy. A save state is sent as it is stored. The archive of a PC game names a place with the first folder of each path, which is game for the install folder and prefix for the Proton prefix
- CAP(Arcade API, #Saves: POST /slots/{slot_id}/saves, #SaveSlot, #SaveVersion, #SaveLease): Save the session's files under its lease as one archive with paths relative to the save root, or as one raw file when the save is a single file, without naming a parent version. The request names the emulator and the ROM facts again, because the lease does not store them, and the client the save came from. The first save of a lease follows the version that was checked out, and each later save follows the lease's previous save. The lease stays active and each save renews it, so a session can save many times, and the answer has the new version with its branch, which the session shows as its save result
- CAP(Arcade API, #Saves: POST /slots/{slot_id}/saves, #SaveVersion, #SaveLease): Make no new version when the files are identical to the lease's previous save, so a repeated call is harmless. A change of the in-game clock alone is a change, so it makes a new version
- CAP(Arcade API, #Saves: POST /slots/{slot_id}/saves, #SaveSlot, #SaveVersion): Store the save of a state slot as the emulator's own file, without converting it. For a save slot, set the emulator the slot requires when a save arrives that cannot be converted for another emulator
- CAP(Arcade API, #Saves: POST /slots/{slot_id}/saves, #SaveSlot, #SaveVersion): Record the console clock that the client reports for the moment of the save, and add the seconds played since the previous save, which the client also reports, to the play time of the version's history. The first save that reports a console clock clears the clock the user set for the next session
- CAP(Arcade API, #Saves: POST /slots/{slot_id}/saves, #SaveSlot, #SaveVersion, #SaveLease): Accept a save under a lease that has expired. When another lease holds the slot by then, or the slot's current version is no longer the save's parent, the save starts a side branch and the slot stays pinned where it is
- CAP(Arcade API, #Saves: POST /slots/{slot_id}/saves, #SaveSlot, #SaveVersion): Pin an empty slot to the branch its first save starts. An empty slot has no versions, so that save has no parent and starts a branch
- CAP(Arcade API, #Saves: POST /slots/{slot_id}/saves, #SaveVersion): Give each new version its branch identifier once, when it is created: the branch of its parent when it is the parent's first child, and its own identifier when it is a later child or has no parent
- CAP(Arcade API, #Saves: DELETE /checkouts/{lease_id}, #SaveLease): Release the lease of a checked out save slot, when the session ends or when the slot was not used. Saving never releases it
- CAP(Arcade API, #Saves: PATCH /checkouts/{lease_id}, #SaveLease): Renew a lease before it expires, so a session that has not saved for a long time keeps its slot

### Captures Route
- CAP(Arcade API, #Captures: POST /captures, #Capture): Add a capture for the session's save slot


# Endpoints

## Saves Route
- [ ] GET /slots
- [ ] POST /slots
- [ ] GET /slots/{slot_id}
- [ ] PATCH /slots/{slot_id}
- [ ] DELETE /slots/{slot_id}
- [ ] POST /slots/{slot_id}/saves
- [ ] POST /checkouts
- [ ] PATCH /checkouts/{lease_id}
- [ ] DELETE /checkouts/{lease_id}
- [ ] POST /branches
- [ ] DELETE /branches/{branch_id}
- [ ] GET /versions
- [ ] PATCH /versions/{version_id}
- [ ] GET /versions/{version_id}/export

## Captures Route
- [ ] GET /captures
- [ ] POST /captures
- [ ] GET /captures/{capture_id}/resolve
- [ ] PATCH /captures/{capture_id}
- [ ] DELETE /captures/{capture_id}