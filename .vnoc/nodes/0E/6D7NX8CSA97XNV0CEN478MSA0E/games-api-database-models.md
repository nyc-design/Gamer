---
node: 6D7NX8CSA97XNV0CEN478MSA0E
hint: services/backend/games_api
author: Claude
tags: [plan]
---
# Games API database models

This note proposes the database models of the Games API, so the game addition flow can be reviewed before any model is written in code. It follows the decisions of 2026-12-29 and leaves the Saves API out. Every name here is a proposal.

## Decisions this note follows

- A **release** is an identified edition of a game, such as "Pokemon Ruby (USA) (Rev 1)". It is a list of files, not one file. A multi-disc game is one release with one file per disc.
- A release is identified by the best evidence its platform offers: a hash found in a dump database, a title ID read from the file, a MAME set, or a store ID for a PC game. A file that matches nothing becomes an unidentified release with a warning.
- **Updates are part of a release.** "Chrono Trigger v1.0" and "Chrono Trigger v1.0 plus update 1.2" are two releases that share the base file.
- **DLC stays separate** from releases, and belongs to a title ID or store ID, not to the game as a whole.
- **An update never replaces a release.** Adding update 1.4 to v1.0 creates a new release and keeps v1.0 and v1.0 plus 1.1, because the user may need an older version, for example for a glitch that a later update removed. Only the user deletes a release.
- **A file is stored in the form its identification reads.** A dump database such as No-Intro or Redump lists the hash of the unarchived file, so a zip or 7z from a source is unpacked when it is acquired and the files inside are stored. A MAME set is identified and loaded as its zip, so it is stored zipped. A format the database or the emulator reads directly, such as CHD or RVZ, is stored as it is.
- **What the Games API hands to a session is ready to play.** The Games API generates the `.m3u` playlist of a multi-disc release, and the arcade does not unpack or assemble anything. RomM does the same: `generate_m3u_content` in `backend/utils/m3u.py` writes the playlist into a multi-file download when the files hold discs and no playlist.
- A game launches with the release the user prefers. Without a preference it launches with the **most recently added** release that is ready, plus every active DLC that is compatible with that release.

## The models at a glance

```mermaid
erDiagram
    Source ||--o{ SourceEntry : lists
    Game ||--o{ SourceEntry : "matched to"
    Game ||--o{ LibraryItem : "added by a user as"
    LibraryItem ||--o{ GameRelease : has
    LibraryItem ||--o{ GameDlc : has
    GameRelease }o--o{ GameFile : "references, with a path"
    GameDlc }o--o{ GameFile : "references, with a path"
    SourceEntry ||--o{ GameFile : "acquired as"
    Game ||--o{ Asset : "shown with"
```

| Model | One document stands for | Belongs to |
|---|---|---|
| `Game` | One title on one platform, from the game catalog | everyone |
| `Source` | One feed, catalog, link or torrent the user registered | a user |
| `SourceEntry` | One obtainable item inside a source, matched to a game | a source |
| `LibraryItem` | One game in a user's library, with the release preference | a user |
| `GameFile` | One file the Games API has asked the Storage API to hold | a user |
| `GameRelease` | One identified edition of a game: base files plus update files | a library item |
| `GameDlc` | One piece of add-on content for a game | a library item |
| `Asset` | One image of a game, platform or manufacturer | everyone or a user |

Three small models are embedded in the documents above and have no collection: `ContentIdentity`, `PlacedFile` and `ContentWarning`.

## Game

A game is one title on one platform. "Chrono Trigger" on the SNES and on the DS are two `Game` documents with the same `game_key`.

| Field | Type | Meaning |
|---|---|---|
| `game_id` | str | Identifier of this document. |
| `game_key` | str | Key of the title across platforms, such as `igdb:1234`. The Saves API already keys save slots by `game_key` and platform. |
| `platform_slug` | str | RomM's universal platform slug, such as `snes` or `switch`. |
| `title` | str | Display title. |
| `alternative_titles` | list[str] | Aliases and regional titles, used when a source entry is matched by name. |
| `first_release_year` | int or None | Shown on the game page. |
| `developer`, `publisher` | str or None | Shown on the game page. |
| `summary` | str or None | Shown on the game page. |
| `metadata_ids` | dict[str, str] | Identifiers at metadata providers, such as `igdb` and `hasheous`. |

## Source

| Field | Type | Meaning |
|---|---|---|
| `source_id` | str | Identifier of this document. |
| `user_id` | str | The user who registered the source. |
| `name` | str | Name the user gave it. |
| `kind` | `feed`, `uploaded_catalog`, `http_link` or `torrent` | How the source reaches Gamer. A feed is read from an address again on every refresh. |
| `format` | str or None | The named format of a feed or an uploaded catalog, such as `hydra`. None for a link or a torrent. See "Source formats" below. |
| `location` | str or None | The feed address, link or magnet link. None for an uploaded catalog. |
| `catalog_file_id` | str or None | Storage API file of an uploaded catalog. |
| `enabled` | bool | A disabled source is not offered when the user adds a game. Files already in the library stay. |
| `last_refresh_at` | datetime or None | When the entries were last read successfully. |
| `last_refresh_error` | str or None | Why the last refresh failed. The entries of the last successful refresh are kept. |
| `entry_count`, `unresolved_entry_count` | int | Shown in the source list. |

### Source formats

A feed or an uploaded catalog must be in a format that Gamer knows by name. The Games API recognises the format from the content, not from a choice of the user, and rejects a file in no known format with a message that lists the formats. An uploaded catalog is the same formats as a file instead of an address. Every format here already exists and is written by other tools, so Gamer defines no format of its own for now.

| `format` | Platforms | Recognised by | What an entry gives | What it lacks |
|---|---|---|---|---|
| `hydra` | PC | JSON with `name` and `downloads` | A title, a size as display text, an upload date, and one or more magnet or file host links (`uris`) | Platform, identifiers and a file list. The size is text such as "Direct DDL", so it may not be a number. |
| `tinfoil` | Switch | JSON with `files`, and optionally `directories` and `titledb` | One link and size per file. The file name carries the title ID and version in brackets, which tells a game from an update or a DLC. | Hashes. A nested index in `directories` must be read too. |
| `internet_archive_item` | Any | The address of an item on archive.org. The Games API reads `https://archive.org/metadata/{identifier}`. | Name, size, MD5, SHA-1 and CRC32 of every file, and a link built from the item and the name | Platform. A hash is of the file as stored, so the hash of a zip is not the hash a dump database lists for the ROM inside. |
| `kekatsu` | Any | Text whose first two lines are a version and a delimiter | Per row: title, platform, region, version, link, file name, size and box art. It is the only format here with a platform on each row. | Hashes. One file per row, so no multi-disc game. |
| `pkgi` | PS3, Vita, PSP | Text with eight comma-separated columns that start with a content ID | Content ID (which holds the title ID), content type, name, link, size and a checksum | One package per row. |
| `fpkgi` | PS4, PS5 | JSON with `DATA`, keyed by link | Name, size, title ID, region and version | Hashes. |

`hydra` is built first, as decided. The others are listed in the order proposed for building them. RomM writes `tinfoil`, `kekatsu`, `pkgi` and `fpkgi` from a library (`backend/endpoints/feeds.py`), so a RomM library can be a Gamer source through any of them.

No existing format lists a multi-file entry with hashes for every platform. That case is covered without a feed: an Internet Archive item and a torrent both list their files, and the Games API groups those files into entries itself.

## SourceEntry

One thing a source offers. Indexing reads only names, sizes and listed paths. It never opens a game file, so the identity of an entry is a guess until the file has been acquired.

| Field | Type | Meaning |
|---|---|---|
| `entry_id` | str | Identifier of this document. |
| `source_id` | str | The source that lists the entry. |
| `name` | str | The name as the source gives it, such as `Chrono Trigger (USA).sfc`. |
| `platform_slug` | str or None | The platform. The format gives it (`hydra` is always PC, `tinfoil` is always Switch, `kekatsu` has a column), or it is guessed from the folder and the file extension. |
| `files` | list[`SourceEntryFile`] | The files that make up the entry. Each has `path` (inside the torrent or pack), `size_bytes`, `location` (a link, or None inside a torrent) and `hashes` when the source lists them. A cartridge game has one, and a `bin`/`cue` disc has several. Empty for an unlisted pack. |
| `locations` | list[str] | Links to the entry as a whole, when the source gives links but no file list. A `hydra` entry has its `uris` here. They are alternatives for the same content. |
| `size_bytes` | int or None | The size of the whole entry. None when the source gives no size or gives text that is not a size. |
| `info_hash` | str or None | The torrent the files are in. |
| `is_unlisted_pack` | bool | True for an entry whose files the source does not list: an archive, or every `hydra` entry. `files` is empty, and the entry is matched by its name alone. The files are listed only when the user selects the entry, from the torrent's metadata for a magnet link or from the file host for a link. |
| `game_id` | str or None | The game the entry was matched to. None while unresolved. |
| `content_type` | `game`, `update` or `dlc` | What the entry is. |
| `expected_identity` | `ContentIdentity` or None | Region, version and title ID read from the name, such as `(USA) (Rev 1)`. |
| `match_status` | `matched`, `needs_review`, `unresolved` or `corrected` | `needs_review` means the game came from a weak title comparison, or `content_type` was guessed from words in the name. `corrected` means the user set `game_id` or `content_type` by hand, or confirmed a `needs_review` match as right, and a refresh must not overwrite it. |

## LibraryItem

| Field | Type | Meaning |
|---|---|---|
| `item_id` | str | Identifier of this document. |
| `user_id` | str | The owner. |
| `game_id` | str | The game. One item per user and game. |
| `preferred_release_id` | str or None | The release the user chose to launch. None means the most recently added release that is ready. |
| `added_at` | datetime | When the game entered the library. |

## GameFile

One file, stored once and referenced by any number of releases and DLC. This is what lets a release with an update share the base file with the release without it.

| Field | Type | Meaning |
|---|---|---|
| `game_file_id` | str | Identifier of this document. |
| `user_id` | str | The owner. |
| `storage_file_id` | str | The Storage API file. The Storage API knows where it is (debrid, direct link or cloud). |
| `pending_storage_file_id` | str or None | The copy being made during a move or a copy to cloud. It replaces `storage_file_id` when it is ready. |
| `file_name` | str | The original name. A `cue` file names its track files, so the name must be kept. |
| `size_bytes` | int or None | Known once the source or the Storage API reports it. |
| `hashes` | dict[str, str] | `crc32`, `md5` and `sha1`, once computed. For a format with a header or with compression, the hash is the one the dump database uses. |
| `embedded_identity` | `ContentIdentity` or None | Title ID, version and content type read from the file's header, on platforms that have one. |
| `source_entry_id` | str or None | Where the file came from. None for an upload. |
| `status` | `registered`, `caching`, `uploading`, `ready` or `failed` | The last state read from the Storage API. |
| `progress_percent` | int or None | Shown as "caching 40 %". |
| `failure_reason` | str or None | Why acquiring the file failed. |

## GameRelease

| Field | Type | Meaning |
|---|---|---|
| `release_id` | str | Identifier of this document. |
| `item_id` | str | The library item, and through it the user and the game. |
| `identity` | `ContentIdentity` | What the release is and how that is known. |
| `label` | str | Display name, such as `Chrono Trigger (USA) (Rev 1)` or `v1.0 + update 1.2`. |
| `files` | list[`PlacedFile`] | Every file of the release with its place in the game folder. |
| `launch_path` | str or None | The relative path the emulator is started with. None for a store game. For a multi-disc release it is the generated playlist. |
| `generated_playlist` | str or None | The content of the `.m3u` file the Games API generated: one disc path per line, in `order`. It is no `GameFile`, because nothing is stored for it. A sheet file such as `cue` or `gdi` stands for its disc, and its track files are not listed. |
| `pc` | `PcRelease` or None | For PC games: `release_type` (`portable`, `installer`, `steam`, `gog`), `store_app_id`, `build_id` and `executable_path`. |
| `status` | `adding`, `ready`, `failed` or `inactive` | `ready` when every file is ready and the identity check has run. `inactive` when an update did not fit its base. |
| `warnings` | list[`ContentWarning`] | Such as "hash does not match". |
| `replaces_release_id` | str or None | Set while this release replaces another. The other release is removed only when this one becomes ready. |
| `added_at` | datetime | Decides the default release. |

## GameDlc

| Field | Type | Meaning |
|---|---|---|
| `dlc_id` | str | Identifier of this document. |
| `item_id` | str | The library item. |
| `identity` | `ContentIdentity` | What the DLC is. Its `family_key` says which releases it fits. |
| `label` | str | Display name. |
| `files` | list[`PlacedFile`] | One file on Switch and 3DS, a folder on Wii U and Vita, a package plus a licence on PS3. Empty for Steam DLC. |
| `minimum_version` | str or None | The lowest release version the DLC loads on, when known. |
| `status` | `adding`, `ready`, `failed` or `inactive` | `inactive` keeps content that could not be confirmed as compatible. |
| `warnings` | list[`ContentWarning`] | As for a release. |
| `added_at` | datetime | When it was added. |

## Embedded models

**`ContentIdentity`** says what a release, DLC or file is.

| Field | Type | Meaning |
|---|---|---|
| `method` | `dump_database`, `embedded_title`, `mame_set`, `store` or `unidentified` | The evidence. |
| `database` | str or None | `no-intro`, `redump`, `mame` and so on. |
| `entry_name` | str or None | The database's name for the entry. |
| `family_key` | str or None | What ties base, updates and DLC together: the title ID on Switch, 3DS, Wii U, Vita and PS3, and the store app ID on PC. None on platforms without updates or DLC. |
| `regions` | list[str] | Such as `USA` or `Europe`. |
| `languages` | list[str] | When the database gives them. |
| `version` | str or None | A revision such as `Rev 1`, or an update version such as `1.2.0`. |

**`PlacedFile`** puts one `GameFile` in a release or DLC.

| Field | Type | Meaning |
|---|---|---|
| `game_file_id` | str | The file. |
| `relative_path` | str | Where the file sits in the game folder of the session. A bare file name for most games, and a path with folders for PS3, Wii U and PC games. |
| `role` | `base`, `disc`, `update` or `licence` | What the file is for. |
| `order` | int | The disc number, or the order in which updates are installed. |

**`ContentWarning`** has `kind` (`hash_mismatch`, `unidentified`, `incompatible`, `missing_file`), `message` and `dismissed_at`.

## Asset

`asset_id`, `owner_kind` (`game`, `platform` or `manufacturer`), `owner_id`, `asset_kind` (`cover`, `logo`, `background` and so on), `storage_file_id`, and `user_id` when a user uploaded it.

## How the flow uses the models

1. **Refresh a source.** The Games API reads the feed or torrent listing and writes one `SourceEntry` per item. It guesses `game_id`, `content_type` and `expected_identity` from the name. The user corrects a wrong guess on the entry.
2. **Add a game.** The user picks a `SourceEntry` or uploads a file. An archive is unpacked first, except on a platform that is identified by the archive, such as MAME. The Games API creates the `LibraryItem` if the game is new to the library, one `GameFile` per file through the Storage API, and one `GameRelease` with status `adding`.
3. **Identify.** When the files are readable, the Games API computes the hash or reads the header and fills `identity`. If the result differs from `expected_identity`, or nothing matches, the release gets a `ContentWarning` and still becomes `ready`.
4. **Add an update.** The user names a target release. The Games API creates a new `GameRelease` whose `files` are the target's base files plus the update file, and the target release stays as it is. An update whose `family_key` differs from the base becomes `inactive` with the reason.
5. **Add DLC.** The Games API creates a `GameDlc`. It is offered at launch only with releases of the same `family_key`.
6. **Launch.** The Arcade API asks for the files of a library item. The Games API picks `preferred_release_id`, or else the `ready` release with the latest `added_at`, adds every `ready` DLC whose `family_key` matches, and returns the files with their `relative_path` and `role`, plus the generated playlist as one more file. The procedure script of the emulator decides where update and DLC files are installed.
7. **Replace or delete.** A replacement is a new release with `replaces_release_id`. Deleting a release or DLC deletes a `GameFile` only when no other release or DLC references it, and only when the user asked for the stored file to be deleted.

## Capability labels

The Library Route of the Games API and the Game Details Page Route of the Client API were relabelled on 2026-12-29 for these models. A release and a DLC each have their own endpoints, and an update is added through the release endpoint.

## Open questions

1. **Where `Game` documents come from.** The flows name a "Game Catalog". Which third-party database answers game search and metadata, and is it read on demand or imported?
2. **How a source entry is matched to a game.** Indexing has only a name, a size and sometimes an ID from the feed, so the match is mostly by title, aliases and platform, not by hash. Which database supplies the titles and aliases?
3. **Which service identifies a release or DLC.** RomM asks Hasheous, which answers a hash with the dump database entry and metadata IDs. The alternative is importing the DAT files into a collection of our own. Platforms without a dump database need the title ID read from the file, for which RomM uses Sigil and rom-converto.
