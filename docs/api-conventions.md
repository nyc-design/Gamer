# API conventions

These rules hold for every Gamer API: the Client API and the internal services. The capability notes, the LikeC4 model, the contracts and the route files all follow them. Change this document first when a rule changes, and then the notes.

## Paths

1. **A path holds an identifier only for the thing the call acts on, and at most one.** Reading, changing and deleting a tool option is `PATCH /tools/options/{option_id}`, not `/tools/{tool_id}/options/{option_id}`.

2. **Creating and listing are flat too.** A create names its parent in the request model, and a list filters by parent in the query. Creating an emulator action is `POST /emulators/actions` with `emulator_id` in the request model, not `POST /emulators/{emulator_id}/actions`. Listing the files of a library item is `GET /library/files?item_id=...`.

3. **A child collection is named after its route's collection.** The path is `/<collection>/<children>` to create or list, and `/<collection>/<children>/{child_id}` for one child. Examples are `/emulators/releases/{release_id}`, `/library/dlc/{dlc_id}` and `/shaders/presets/{preset_id}`, because a shader preset is made from one shipped shader.

4. **A property or an operation of one thing comes after that thing's identifier.** The identifier is still the thing acted on, and the last word is not a collection of records. Examples are `PUT /games/{game_id}/preferred-release`, `POST /sessions/{session_id}/stop`, `POST /sources/{source_id}/refresh` and `PUT /files/{file_id}/content`. An action started on a session is a command on that session, so `POST /sessions/{session_id}/actions` belongs here.

5. **A value is never in both the path and the request model.** Everything that is not the identifier of the thing acted on goes in the request model, or in query parameters for a `GET`.

6. **A router declares a static path before `/{id}`.** `GET /library/files` must be declared before `GET /library/{item_id}`, or the word `files` is read as an identifier.

## Words

7. **An endpoint that returns a download link ends in `/resolve`.** `export` is kept for a file that is converted first, such as a save version in a chosen format.

8. **One `PATCH` changes one thing.** The fields of its request model are optional. `PATCH /sessions/{session_id}` switches configurations and adds games, save slots and tools to a running session. Its fields for games, save slots and tools only add, because nothing is removed from a running session. It returns the commands it queued.

## Who calls what

9. **The Client API follows the web app's pages.** It is a backend for the frontend, so its routes are named after pages and its endpoints after what a page shows and does. A part of one page's data keeps the page's identifier, such as `GET /games/{game_id}/additions` and `GET /sessions/{session_id}/choices`.

10. **The Games API and the Saves API resolve their own files.** Each has its own `/resolve` endpoints, which call the Storage API behind them. A caller of the Games API or the Saves API never needs the Storage API.

11. **Every call of the Arcade Agent goes to the Arcade API's Agent Route, under `/agent`.** No other caller uses that route. The agent's credential names the arcade, so no path holds an arcade identifier: `POST /agent/enroll`, `POST /agent/commands/claim`, `POST /agent/commands/{command_id}/markers` and `POST /agent/commands/{command_id}/finished`. The contract in the Gamer-Arcade repository still has the older `/arcades/...` paths and is to follow.

12. **The WebDAV paths are the only exception to rule 1.** `/webdav/{session_id}/{path}` holds a session and a file path, because WebDAV clients need it.

## Records

13. **A runner is an emulator.** What starts a PC game, such as Proton or Steam, is an emulator record whose `kind` is `runner`. There is no Runners Route, and `GET /emulators` filters by kind.

14. **There is no shared configuration record.** Controller mappings, hotkey profiles, shader presets and emulator configurations are four record types, each with its own model, because they share no fields. The first three have their own routes in the Arcade API, and emulator configurations are in the Emulators Route as `/emulators/configurations`.

15. **A save branch has an identifier but no record.** Each save version gets a branch identifier once, when it is created: the branch of its parent when it is the parent's first child, and its own identifier when it is a later child or has no parent. A branch is therefore named after its first version, the name never changes, and the field is never rewritten. A slot is pinned to a whole branch, never to an older version of one. Restoring an older version with `POST /branches` makes a copy of it with a new identifier and the same parent, which starts a new branch and leaves the old branch whole. The Saves API returns a slot's branches with `GET /slots/{slot_id}`, ends one with `DELETE /branches/{branch_id}`, which marks the version the branch is named after, and takes `branch_id` when a slot is pinned.

16. **A caller never names a parent version to add a save.** `POST /slots/{slot_id}/saves` is the one way to add a save, and there is no `POST /versions`. With a lease, the save follows the version that was checked out or the lease's previous save, each save renews the lease, and the lease stays active until `DELETE /checkouts/{lease_id}` releases it. `POST /checkouts` creates a lease and `PATCH /checkouts/{lease_id}` renews one. A save under a lease that has expired is still accepted. It starts a side branch when another lease holds the slot by then, or when the slot's current version is no longer its parent, so the lease that holds the slot is never pushed off the pinned branch. Without a lease, the save follows the latest version of the branch the slot is pinned to. While a slot is checked out, uploading, a second checkout, pinning, ending a branch and deleting are refused.

## Capability notes

17. **A CAP line carries at most one endpoint label.** A need that takes two calls is two lines, such as creating a storage record with `POST /files` and uploading its content with `PUT /files/{file_id}/content`.

18. **A CAP line says what one consumer uses an endpoint for.** The endpoint still returns the same response to every caller. `GET /library/{item_id}` returns the full library item, and the Arcade API's line only says that it reads the platform from it.

19. **The Client API's endpoint list names the service endpoints each endpoint calls.** They are a plain list under the endpoint, one line per call, such as `- Saves API: POST /branches` under `POST /save-slots/versions/{version_id}/restore`. An endpoint that calls no service says "no service call". Change this list when a Client API endpoint or the service endpoint behind it changes.

20. **A router carries the shared first segment of its paths in its prefix.** Every endpoint is served under `/api`. When all endpoints of a route start with the same segment, the router has the prefix `/api/<segment>`, such as `/api/agent`, and each decorator holds only the rest of the path. A route whose endpoints start with different segments, such as the Saves Route with `/slots`, `/checkouts`, `/branches` and `/versions`, has the prefix `/api` alone. The notes and the LikeC4 model always write the full path without `/api`.

## Saves and game files

These rules exist because the Arcade API is not the only caller of the Games API and the Saves API. Gamer's RomM API and native apps on a phone will call them too, so nothing here depends on the layout of an arcade.

21. **A save version is stored as one Sigil unit, and only the Saves API runs Sigil.** A unit is one raw file, or one ZIP of several files or of the save folders, in the form Sigil defines for the platform. A PC save is not Sigil's: it is stored as one ZIP of the save folders that the Ludusavi Manifest names. No caller converts a save or knows an emulator's save layout.

22. **A save travels as one archive whose paths are relative to the save root.** This is RomM's shape for a converted save: one raw file when the save is a single file, and otherwise a ZIP. The save root is the folder an emulator keeps its saves in, and the caller decides where that folder is on its machine. Pokémon X for Azahar is `sdmc/Nintendo 3DS/<id0>/<id1>/title/00040000/00055d00/data/00000001/main`. A PC save has no single folder, so the first folder of each path names a place from a fixed list: `game` for the install folder and `prefix` for the Proton prefix. The archive holds no manifest. `GET /versions/{version_id}/export` sends a version as such an archive, converted as it is sent, so the Saves API stores no converted copy. A session downloads the version it checked out from that endpoint. `POST /slots/{slot_id}/saves` takes an archive of the same shape. There is no endpoint for one file of a save.

23. **A checkout, a save and an export each name the emulator and carry the ROM facts of the release.** Each request has `emulator`, `core`, `options` and `profile`, named as RomM's save endpoints name them, plus the ROM facts: the file name the emulator loads the game under, and what Sigil read from that file (title identifier, save identifier, features and game identifiers). Many emulators name a save after the ROM file or after the title identifier, and one game can have releases with different title identifiers, so the facts belong to the release and are not stored on the save slot. The Saves API does not call the Games API. The Games API returns the ROM facts with a release's files (`GET /library/files`), and the caller passes them on. The lease does not remember the emulator or the ROM facts, so a save under a lease names them again, as RomM's save upload does. A checkout also answers with the paths the emulator saves to, so the caller knows what to send back, also for an empty slot.

24. **Any change to a save's files is a new version.** Identical files make no version. A change of the in-game clock alone is a change, so Sigil's clock-free identity hash is not used to compare saves.

25. **A save version carries the console clock, and a save slot says how that clock moves between sessions.** The console clock is the date and time the emulated console shows. A user can play a game in the year it came out, so the dates the game writes into its save are the dates of that time. Nothing in this rule knows about a particular game.

    - A slot has a clock mode. With `real`, the emulator uses the real clock and no clock is set. With `paused`, the clock stops between sessions: a session starts at the clock of the version it loads, plus a gap the user sets, which is 5 minutes unless changed. With `running`, the clock keeps going between sessions: a session starts at the clock of the version it loads, plus the real time since that version was saved.
    - The user can set the console clock of the next session, to start a playthrough on a chosen date or to jump to one. The first save that reports a console clock clears it, so a session that never saved leaves it in place.
    - `POST /checkouts` answers with the clock to start the emulator at, and the client sets it. The Arcade Agent does so with libfaketime or with the emulator's own clock setting.
    - Each save reports the console clock at the moment of the save and the seconds played since the previous save. The client reports both, because a save can arrive long after it was made. Sigil reads neither value from a save.
    - A version's play time covers its whole history, so each branch has its own total, and restoring an older version brings back its clock and its play time. A slot's play time is that of its current version.
    - A slot in `paused` or `running` mode cannot be checked out by a client that cannot set the emulator's clock, because the game would see the real date. A slot in `real` mode can be checked out by any client.
    - A console clock has no time zone. The reading is stored as if it were UTC, so 21:30 on the console is stored as 21:30 UTC.

26. **A save version names the client it came from.** The caller sends a client name with each save, such as `gamer-arcade`, `gamer-web` or the name of a RomM client. The Saves API does not keep a list of clients, so a new client needs no change to it. A version does not record whether it was a session's save or an upload. A copy names the version it copies.

27. **A save state is a save slot of kind `state`.** A slot has a kind, `save` or `state`, which is set when the slot is created and never changes. A save is the game's own save, such as a battery file, and a save state is an emulator's snapshot of the whole machine, such as an mGBA `.ss1` file. A state slot has versions, branches, leases and a console clock like any slot. It differs in two ways. Its versions are stored as the emulator's own file and are never converted, because only the emulator that wrote a state can read it. It always names the one emulator it requires, from creation on. A caller places a state in the emulator's state folder and a save in the save folder.

28. **A slot that loads in one emulator only names that emulator.** `required_emulator` is stored on the slot, so a list of slots shows which emulators can use each. A state slot always has it. A save slot gets it when a save arrives that Sigil cannot convert for another emulator. A checkout that names another emulator is refused.
