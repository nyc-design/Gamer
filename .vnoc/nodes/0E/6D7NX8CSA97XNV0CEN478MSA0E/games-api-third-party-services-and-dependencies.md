---
node: 6D7NX8CSA97XNV0CEN478MSA0E
hint: services/backend/games_api
author: Claude
tags: [plan]
---
# Games API third-party services and dependencies

This note lists every outside service, dataset and library the Games API would depend on, and for each one the endpoints that use it. The endpoints and their capabilities are in [games-api-tasks.md](games-api-tasks.md), and the models are in [Games API database models](games-api-database-models.md).

Every choice here is a proposal from 2026-12-29. It follows what RomM uses (`backend/handler/metadata/` in RomM). Coverage per platform, rate limits and terms of use have not been checked yet.

## Format

One line says that one endpoint uses one third party:

```
- DEP(<third party>, #<Route>: <METHOD /path>, #<DatabaseModel>, …, #<kind>): <what the third party does for this endpoint>
```

- The third party is the owner, so TodoForge filters it with `owner:"IGDB"`.
- The first label is the route and endpoint, written exactly as in the CAP lines, so `Library:` or `label:"Library: POST /library"` filters them.
- The object labels are the database models that the third party's answer fills or changes, such as `#GameRelease`.
- The last label is the kind: `#public-api` for a web service someone else runs, `#dataset` for data we download and keep, and `#library` for a package that runs inside our service.
- As for CAP lines: no checkbox, no parentheses inside the metadata, at most 200 characters of metadata, and no `@word` in the text.

A capability that only reads what an earlier call stored has no line. For example, listing the sources of a game reads the matches a refresh stored and does not call IGDB.

## IGDB

The catalog of games. A `Game` document is an IGDB game on one platform, and `game_key` is `igdb:<id>`. IGDB also gives the alternative titles that source matching needs.

### Games Route
- DEP(IGDB, #Games: GET /games, #Game, #public-api): Search games by title and cache each result as a Game document
- DEP(IGDB, #Games: GET /games/{game_id}, #Game, #public-api): Get title, year, developer, publisher, summary and platform of a game

### Sources Route
- DEP(IGDB, #Sources: POST /sources/{source_id}/refresh, #SourceEntry, #Game, #public-api): Match each entry to a game by searching titles and alternative titles on the entry's platform, after tags such as USA or Rev 1 are stripped from the name
- DEP(IGDB, #Sources: PATCH /sources/entries/{entry_id}, #SourceEntry, #Game, #public-api): Search the game the user picks when correcting a match

### Library Route
- DEP(IGDB, #Library: POST /library, #LibraryItem, #Game, #public-api): Match an uploaded file that belongs to no known game by its name

### Assets Route
- DEP(IGDB, #Assets: GET /assets, #Asset, #public-api): Get cover and artwork addresses of a game

## Hasheous

A hash lookup service. One request with a file's CRC32, MD5 and SHA-1 returns the matching No-Intro or Redump entry with its regions and languages, and the IGDB ID of the game. It replaces importing the dump database files ourselves. The cost is that identification waits when Hasheous is unreachable, so a release stays `adding` and is retried.

### Library Route
- DEP(Hasheous, #Library: POST /library, #GameRelease, #GameFile, #public-api): Look up the hashes of the first release's files to fill its identity, which is the database, entry name, regions, languages and version
- DEP(Hasheous, #Library: POST /library/{item_id}/releases, #GameRelease, #GameFile, #public-api): Look up the hashes of an added or replacing release's files to fill its identity, and warn when nothing matches
- DEP(Hasheous, #Library: POST /library/{item_id}/releases, #GameRelease, #SourceEntry, #public-api): Compare the IGDB ID returned for a hash with the game the source entry was matched to, and warn when they differ

## Playmatch

A service that maps a file name, size and hash to provider IDs such as the IGDB ID. RomM uses it beside the provider searches. It is a candidate only if IGDB title search matches too few source entries.

### Sources Route
- DEP(Playmatch, #Sources: POST /sources/{source_id}/refresh, #SourceEntry, #public-api): Look up an entry's file name and size to get an IGDB ID, before or instead of the title search

## Sigil

The library `rommapp/argosy-sigil`, which the Saves API already plans to use for saves. Here it reads the header of a game file. It covers the platforms where a dump database is unreliable or absent: Switch, 3DS, Wii U, Vita and PS3. RomM adds rom-converto for some formats, which needs checking.

### Library Route
- DEP(Sigil, #Library: POST /library, #GameRelease, #GameFile, #library): Read the title ID and version from a file, which become the family key and version of the first release
- DEP(Sigil, #Library: POST /library/{item_id}/releases, #GameRelease, #GameFile, #library): Read the title ID and version of an added release or update, and make the release inactive when an update's title ID does not belong to the base
- DEP(Sigil, #Library: POST /library/{item_id}/dlc, #GameDlc, #GameFile, #library): Read the title ID and content type of a DLC, so it is offered only with releases of the same family key

## Steam

The user's Steam login is held by the Credentials API and used on the arcade, not here.

### Library Route
- DEP(Steam, #Library: POST /library, #GameRelease, #public-api): Confirm the app ID of a Steam game, which is the release's identity and family key, with no file stored
- DEP(Steam, #Library: POST /library/{item_id}/dlc, #GameDlc, #public-api): List the DLC app IDs of a Steam game, each of which is a DLC with no files

## GOG

### Library Route
- DEP(GOG, #Library: POST /library, #GameRelease, #public-api): Confirm the product ID and build of a GOG installer, which identify the release

## MAME set list

The list of ROM sets that a MAME version publishes. It changes with each MAME version, so it has to match the MAME version of our emulator package. RomM takes arcade titles from ArcadeDB (`arcadedb_handler.py`), which could cover sets that IGDB lacks.

### Library Route
- DEP(MAME set list, #Library: POST /library, #GameRelease, #GameFile, #dataset): Identify a zip by its set name and the hashes of the ROMs inside it, and name the parent set and BIOS set it needs
- DEP(MAME set list, #Library: POST /library/{item_id}/releases, #GameRelease, #GameFile, #dataset): Identify the zip of an added or replacing arcade release in the same way

## SteamGridDB

A candidate for images, if IGDB's covers are not enough. It has covers, logos and backgrounds, and RomM uses it for the same.

### Assets Route
- DEP(SteamGridDB, #Assets: GET /assets, #Asset, #public-api): Get default game, platform and manufacturer images when the user uploaded none

## Archive readers

Libraries that read zip and 7z files, such as Python's `zipfile` and `py7zr`. RomM uses the same pair. Where the unpacking runs is open, because the file is in the Storage API's hands and may be several gigabytes.

### Library Route
- DEP(Archive readers, #Library: POST /library, #GameFile, #library): Unpack an archive from a source or an upload, so files are stored in the form the hash lookup reads, except MAME zips
- DEP(Archive readers, #Library: POST /library/{item_id}/releases, #GameFile, #library): Unpack the archive of an added release or update
- DEP(Archive readers, #Library: POST /library/{item_id}/dlc, #GameFile, #library): Unpack the archive of a DLC

## Not third parties of the Games API

- **Debrid services, torrents and cloud storage** belong to the Storage API. The Games API only calls the Storage API's Files Route and Torrents Route.
- **Dump databases (No-Intro, Redump)** are reached through Hasheous, not directly.

## Open questions

1. Is Hasheous acceptable as a live dependency, or should the dump database files be imported into a collection of our own? That would change its kind to `#dataset`.
2. Does IGDB title search match enough source entries, or is Playmatch needed?
3. Which platforms can Sigil read, and where is rom-converto needed?
4. Where does unpacking an archive run: in the Games API, in the Storage API, or in a job?
5. Which service supplies platform and manufacturer images?
