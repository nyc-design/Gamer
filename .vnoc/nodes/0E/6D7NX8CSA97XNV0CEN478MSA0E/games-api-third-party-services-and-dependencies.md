---
node: 6D7NX8CSA97XNV0CEN478MSA0E
hint: services/backend/games_api
author: Claude
tags: [plan]
---
# Games API third-party services and dependencies

This note lists every outside service and library the Games API would depend on, and under each one the capabilities that need it. The capabilities are the CAP lines of [games-api-tasks.md](games-api-tasks.md), named here by their endpoint and text. The models are in [Games API database models](games-api-database-models.md).

Every choice here is a proposal from 2026-12-29. It follows what RomM uses (`backend/handler/metadata/` in RomM). Coverage per platform, rate limits and terms of use have not been checked yet.

| Third party | Kind | Used for | Status |
|---|---|---|---|
| IGDB | Web API | Game search, metadata, matching source entries by title | Proposed |
| Hasheous | Web API | Identifying a release by file hash | Proposed |
| Playmatch | Web API | Matching a file name to a game | Candidate, second to IGDB |
| Sigil | Library | Reading the title ID, version and content type from a file | Proposed |
| Steam | Web API | Identity and metadata of Steam games | Proposed |
| GOG | Web API | Identity and metadata of GOG games | Proposed |
| MAME set list | Data file | Identifying arcade sets | Proposed |
| SteamGridDB | Web API | Game, platform and manufacturer images | Candidate |
| Archive readers | Libraries | Unpacking zip and 7z files | Proposed |

## IGDB

The catalog of games. A `Game` document is an IGDB game on one platform, and `game_key` is `igdb:<id>`. IGDB also gives alternative titles, which source matching needs.

- `GET /games`, "Game search": search IGDB by title, and cache each result as a `Game` document.
- `GET /games/{game_id}`, "Game metadata": title, year, developer, publisher, summary and platform.
- `POST /sources/{source_id}/refresh`, "Refresh a game source": for each entry, strip tags such as `(USA) (Rev 1)` from the name and search IGDB titles and alternative titles on the entry's platform. The best result becomes the entry's `game_id`, and a weak result leaves the entry at `needs_review`.
- `GET /sources/entries`, "List available sources for a game" and "List available sources for an update or a DLC of a game": no call at request time. These read the matches that the refresh stored.
- `PATCH /sources/entries/{entry_id}`, "Correct the game or content type matched to a source entry": the game the user picks comes from the IGDB search above.
- `POST /library`, "Game addition": an uploaded file that belongs to no known game is matched by name in the same way.
- `GET /assets`, "Get Game assets": cover and artwork addresses, unless SteamGridDB is chosen for images.

## Hasheous

A hash lookup service. One request with a file's CRC32, MD5 and SHA-1 returns the matching No-Intro or Redump entry with its regions and languages, and the IGDB ID of the game. It replaces importing the dump database files ourselves. The cost is that identification waits when Hasheous is unreachable, so a release stays `adding` and is retried.

- `POST /library`, "Game addition", and `POST /library/{item_id}/releases`, "Add another release of a game" and "Replace a release of a game": once the files are readable, their hashes are looked up and the answer fills the release's `identity` (database, entry name, regions, languages, version). No match produces the "matches no known release" warning.
- `GET /library/{item_id}`, "Game library details with every release and DLC, their files, identification, warnings and addition progress": shows what the lookup stored. No call at request time.
- `PATCH /library/{item_id}/releases/{release_id}`, "Correct the identification of a release": none. The user's correction overrides the lookup and is not checked against it.
- `POST /sources/{source_id}/refresh`: none. Indexing never opens a file, so there is no hash to look up.

Hasheous also returns the IGDB ID for a hash. When that ID differs from the game the source entry was matched to by name, the release gets a warning.

## Playmatch

A service that maps a file name, size and hash to provider IDs such as the IGDB ID. RomM uses it beside the provider searches. It is a candidate for source matching only if IGDB title search matches too few entries.

- `POST /sources/{source_id}/refresh`, "Refresh a game source": look up the entry's file name and size to get an IGDB ID, before or instead of the title search.

## Sigil

The library `rommapp/argosy-sigil`, which the Saves API already plans to use for saves. Here it reads the header of a game file. It covers the platforms where a dump database is unreliable or absent: Switch, 3DS, Wii U, Vita and PS3. RomM adds rom-converto for some formats, which needs checking.

- `POST /library` and `POST /library/{item_id}/releases`, "Game addition" and "Add another release of a game": read the title ID and version, which become `family_key` and `version` of the release.
- `POST /library/{item_id}/releases`, "Add an update to a release": read the update's title ID and version. A title ID that does not belong to the base makes the new release `inactive`.
- `POST /library/{item_id}/dlc`, "DLC addition": read the title ID and content type, so the DLC is offered only with releases of the same `family_key`.
- `GET /library/{item_id}/files`, "List the files a session launches": none at request time. The stored `family_key` decides which DLC is included.

## Steam

- `GET /games` and `GET /games/{game_id}`: IGDB lists the Steam app ID of a PC game. Steam itself is needed only for what IGDB lacks, such as the list of a game's DLC.
- `POST /library`, "Game addition" for a Steam game: the app ID is the release's identity and `family_key`. No file is stored.
- `POST /library/{item_id}/dlc`, "DLC addition": a Steam DLC is an app ID with no files.
- `GET /library/{item_id}`, "Get release type and store IDs of a PC game" (Arcade API): returns the stored app ID, so the arcade installs the game through Steam.

The user's Steam login is held by the Credentials API and used on the arcade, not here.

## GOG

- `POST /library`, "Game addition" for a GOG installer: the product ID and build identify the release.
- `GET /library/{item_id}`, "Get release type and store IDs of a PC game" (Arcade API): returns the stored product ID and the release type `installer`.

## MAME set list

The list of ROM sets that a MAME version publishes. It is a file, not a service, and it changes with each MAME version, so it has to match the MAME version of our emulator package.

- `POST /library` and `POST /library/{item_id}/releases`: identify a zip by its set name and the hashes of the ROMs inside it. The zip is stored as it is.
- `GET /library/{item_id}/files`, "List the files a session launches": a set that needs a parent set or a BIOS set lists those zips too.

RomM takes arcade metadata from ArcadeDB (`arcadedb_handler.py`), which could give titles for sets that IGDB lacks.

## SteamGridDB

A candidate for images, if IGDB's covers are not enough. It has covers, logos and backgrounds for games, and RomM uses it for the same.

- `GET /assets`, "Get Game assets", "Get Platform assets" and "Get Manufacturer assets": default images when the user has uploaded none.
- `POST /assets` and `DELETE /assets/{asset_id}`: none. Uploaded images go to the Storage API.

## Archive readers

Libraries that read zip and 7z files, such as Python's `zipfile` and `py7zr`. RomM uses the same pair.

- `POST /library`, `POST /library/{item_id}/releases` and `POST /library/{item_id}/dlc`: unpack an archive from a source or an upload, so the files are stored in the form the hash lookup reads. MAME zips are not unpacked.

Where the unpacking runs is open, because the file is in the Storage API's hands and may be several gigabytes.

## Not third parties of the Games API

- **Debrid services, torrents and cloud storage** belong to the Storage API. The Games API only calls the Storage API's Files Route and Torrents Route.
- **Dump databases (No-Intro, Redump)** are reached through Hasheous, not directly.

## Open questions

1. Is Hasheous acceptable as a live dependency, or should the dump database files be imported into a collection of our own?
2. Does IGDB title search match enough source entries, or is Playmatch needed?
3. Which platforms can Sigil read, and where is rom-converto needed?
4. Where does unpacking an archive run: in the Games API, in the Storage API, or in a job?
5. Which service supplies platform and manufacturer images?
