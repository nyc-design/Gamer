---
node: 6D7NX8CSA97XNV0CEN478MSA0E
hint: services/backend/games_api
---
# games-api-capabilities

## Client API

### Games Route
- CAP(Client API, #Games: GET /games, #Game): Game search
- CAP(Client API, #Games: GET /games, #Game): Game search as the user types, for picking the game a source entry belongs to
- CAP(Client API, #Games: GET /games/{game_id}, #Game): Game metadata

### Sources Route
- CAP(Client API, #Sources: POST /sources, #Source): Add game source from a feed or an uploaded catalog file in a supported format, a link or a torrent
- CAP(Client API, #Sources: POST /sources, #Source): Recognise the format of a feed or uploaded file from its content, and reject one in no supported format with the list of supported formats
- CAP(Client API, #Sources: POST /sources, #Source, #SourceEntry): Report how many entries a new source has, and how many are matched, need review or are unresolved
- CAP(Client API, #Sources: GET /sources, #Source): List game sources with their status
- CAP(Client API, #Sources: POST /sources/{source_id}/refresh, #Source, #SourceEntry): Refresh a game source
- CAP(Client API, #Sources: PATCH /sources/{source_id}, #Source): Disable / enable a game source
- CAP(Client API, #Sources: PATCH /sources/{source_id}, #Source, #SourceEntry): Change the name, address or catalog file of a game source, and read its entries again when the address or file changed
- CAP(Client API, #Sources: DELETE /sources/{source_id}, #Source): Delete game source catalogs
- CAP(Client API, #Sources: GET /sources/entries, #SourceEntry): Search the entries of all game sources
- CAP(Client API, #Sources: GET /sources/entries, #SourceEntry): Search the entries of one game source
- CAP(Client API, #Sources: GET /sources/entries, #SourceEntry): Filter source entries by match status
- CAP(Client API, #Sources: GET /sources/entries, #SourceEntry): List available sources for a game
- CAP(Client API, #Sources: PATCH /sources/entries/{entry_id}, #SourceEntry): Correct the game or content type matched to a source entry
- CAP(Client API, #Sources: PATCH /sources/entries/{entry_id}, #SourceEntry): Confirm that a match that needs review is right, so a refresh does not change it
- CAP(Client API, #Sources: POST /sources/{source_id}/refresh, #SourceEntry): Mark an entry as needing review when its game came from a weak title comparison or its content type was guessed from its name
- CAP(Client API, #Sources: POST /sources/{source_id}/refresh, #SourceEntry): Index an entry that the format gives no file list for as an unlisted pack, with its links and without files
- CAP(Client API, #Sources: GET /sources/entries, #SourceEntry): List available sources for an update or a DLC of a game

### Library Route
- CAP(Client API, #Library: POST /library, #LibraryItem, #GameRelease, #GameFile): Game addition, which adds the game to the library with its first release
- CAP(Client API, #Library: POST /library, #GameRelease, #GameFile): Fill the executable path of the first release of a PC game when the data of its store names the executable, and leave it empty otherwise
- CAP(Client API, #Library: GET /library, #LibraryItem): List and search games
- CAP(Client API, #Library: GET /library/{item_id}, #LibraryItem, #GameRelease, #GameDlc, #GameFile): Game library details with every release and DLC, their files, identification, warnings and addition progress
- CAP(Client API, #Library: PATCH /library/{item_id}, #LibraryItem): Set or clear the preferred release of a game
- CAP(Client API, #Library: DELETE /library/{item_id}, #LibraryItem, #GameRelease, #GameDlc): Delete games
- CAP(Client API, #Library: POST /library/releases, #GameRelease, #GameFile): Add another release of a game from a source entry, an upload, a torrent or a link
- CAP(Client API, #Library: POST /library/releases, #GameRelease, #GameFile): Fill the executable path of a new PC release when the data of its store names the executable, and leave it empty otherwise
- CAP(Client API, #Library: POST /library/releases, #GameRelease, #GameFile): Add an update to a release, which creates a new release and keeps the release it was added to
- CAP(Client API, #Library: POST /library/releases, #GameRelease, #GameFile): Replace a release of a game, keeping the old release until the new one is ready
- CAP(Client API, #Library: PATCH /library/releases/{release_id}, #GameRelease): Correct the identification of a release
- CAP(Client API, #Library: PATCH /library/releases/{release_id}, #GameRelease, #GameFile): Set the executable path of a PC release to one of its files
- CAP(Client API, #Library: PATCH /library/releases/{release_id}, #GameRelease, #GameFile): Move the storage location of a release
- CAP(Client API, #Library: PATCH /library/releases/{release_id}, #GameRelease): Dismiss identification warnings of a release
- CAP(Client API, #Library: DELETE /library/releases/{release_id}, #GameRelease, #GameFile): Delete a release, and its files when no other release or DLC uses them
- CAP(Client API, #Library: POST /library/dlc, #GameDlc, #GameFile): DLC addition
- CAP(Client API, #Library: PATCH /library/dlc/{dlc_id}, #GameDlc): Correct the identification of a DLC
- CAP(Client API, #Library: PATCH /library/dlc/{dlc_id}, #GameDlc, #GameFile): Move the storage location of a DLC
- CAP(Client API, #Library: PATCH /library/dlc/{dlc_id}, #GameDlc): Dismiss identification warnings of a DLC
- CAP(Client API, #Library: DELETE /library/dlc/{dlc_id}, #GameDlc, #GameFile): Delete a DLC of a game
- CAP(Client API, #Library: GET /library/files/{file_id}/resolve, #GameFile): Resolve the download link of a file of a release or a DLC, so that a user can download the file

### Assets Route
- CAP(Client API, #Assets: GET /assets, #Asset): Get Platform assets
- CAP(Client API, #Assets: GET /assets, #Asset): Get Game assets
- CAP(Client API, #Assets: GET /assets, #Asset): Get Manufacturer assets
- CAP(Client API, #Assets: POST /assets, #Asset): Upload game/platform/manufacturer assets
- CAP(Client API, #Assets: DELETE /assets/{asset_id}, #Asset): Delete game/platform/manufacturer assets

## Arcade API

### Library Route
- CAP(Arcade API, #Library: GET /library/{item_id}, #LibraryItem): Get a game's library details, to confirm that the user has the game and to read its platform for the Arcade API's own check that a session's games are on one platform
- CAP(Arcade API, #Library: GET /library/{item_id}, #GameRelease): Get release type and store IDs of a PC game
- CAP(Arcade API, #Library: GET /library/{item_id}, #GameRelease): Check release availability for a game added during a session
- CAP(Arcade API, #Library: GET /library/files, #LibraryItem, #GameRelease, #GameDlc, #GameFile): List the files a session launches for the library item given in the query, with their sizes, relative paths and roles for the session WebDAV, which are the files of the release named in the query, or of the preferred or most recently added release when the query names none, the compatible DLC and a generated playlist for a multi-disc game
- CAP(Arcade API, #Library: GET /library/files, #GameRelease, #GameFile): Get the ROM facts of the release with its files, which are the file name the emulator loads and the title identifier, save identifier, features and game identifiers that Sigil read from that file, to pass them on to the Saves API when a save slot is checked out. The Saves API does not call the Games API, so every caller passes these facts on
- CAP(Arcade API, #Library: GET /library/files/{file_id}/resolve, #GameFile): Resolve the download link of a game file, at the moment the session WebDAV reads the file

## Future capabilities

These are not planned for the first version and have no endpoint. The label `#future` filters them in TodoForge.

- CAP(Client API, #unmapped, #GameRelease, #GameFile, #future): Convert the files of a release to another format, such as a bin and cue disc to CHD or an ISO to RVZ, to save storage or to suit an emulator
- CAP(Client API, #unmapped, #GameRelease, #GameFile, #future): Show the progress of a conversion and keep the original release until the converted one is ready
- CAP(Arcade API, #unmapped, #GameRelease, #GameFile, #future): Get the files of a release in the format the session's emulator reads, converting when the stored format does not fit


# Endpoints

## Games Route
- [ ] GET /games
- [ ] GET /games/{game_id}

## Sources Route
- [ ] POST /sources
- [ ] GET /sources
- [ ] GET /sources/entries
- [ ] PATCH /sources/entries/{entry_id}
- [ ] PATCH /sources/{source_id}
- [ ] POST /sources/{source_id}/refresh
- [ ] DELETE /sources/{source_id}

## Library Route
- [ ] POST /library
- [ ] GET /library
- [ ] GET /library/files
- [ ] GET /library/{item_id}
- [ ] PATCH /library/{item_id}
- [ ] DELETE /library/{item_id}
- [ ] POST /library/releases
- [ ] PATCH /library/releases/{release_id}
- [ ] DELETE /library/releases/{release_id}
- [ ] POST /library/dlc
- [ ] PATCH /library/dlc/{dlc_id}
- [ ] DELETE /library/dlc/{dlc_id}
- [ ] GET /library/files/{file_id}/resolve

## Assets Route
- [ ] GET /assets
- [ ] POST /assets
- [ ] DELETE /assets/{asset_id}
