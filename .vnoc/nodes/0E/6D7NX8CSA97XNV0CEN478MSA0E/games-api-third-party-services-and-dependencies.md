---
node: 6D7NX8CSA97XNV0CEN478MSA0E
hint: services/backend/games_api
author: Claude
tags: [plan]
---
# Games API third-party services and dependencies

This note lists every outside service, dataset and library the Games API would depend on, and for each one the endpoints that use it. The endpoints and their capabilities are in [games-api-capabilities.md](games-api-capabilities.md), and the models are in [Games API database models](games-api-database-models.md).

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

A candidate for PC game images. It has covers, logos and backgrounds per game and nothing for platforms or manufacturers. RomM uses it for covers.

### Assets Route
- DEP(SteamGridDB, #Assets: GET /assets, #Asset, #public-api): Get covers, logos and backgrounds of a PC game, which the retro databases cover poorly

## ScreenScraper

A database of retro games with the widest set of images, and the only one here with images for all three asset owners: games (`mediaJeu`), platforms (`mediaSysteme`: logo, wheel, photo, controller, background) and companies (`mediaCompagnie`: logo). It also answers a file hash with the game and the dump, so it is a second identifier beside Hasheous. Each user needs an account, and requests are limited per day.

### Assets Route
- DEP(ScreenScraper, #Assets: GET /assets, #Asset, #public-api): Get box art, logo, fan art, screenshot, bezel, manual and video of a game, by region
- DEP(ScreenScraper, #Assets: GET /assets, #Asset, #public-api): Get logo, wheel, photo, controller and background of a platform
- DEP(ScreenScraper, #Assets: GET /assets, #Asset, #public-api): Get the logo of a manufacturer, which is the company of a platform, developer or publisher

### Library Route
- DEP(ScreenScraper, #Library: POST /library/{item_id}/releases, #GameRelease, #GameFile, #public-api): Look up a file's hashes when Hasheous has no match, and read region and revision from the matching dump

## LaunchBox Games Database

A downloadable database (`Metadata.zip`, refreshed daily) with games, platforms, alternate names and image lists, plus `Files.xml`, which maps known file names to games, and `Mame.xml`, which maps MAME set names to titles. The images are fetched from `images.launchbox-app.com`. RomM imports it in a scheduled task. Whether it has manufacturer images is not confirmed: the platform records name the manufacturer as text.

### Assets Route
- DEP(LaunchBox Games Database, #Assets: GET /assets, #Asset, #dataset): Get box art, clear logo, fan art, screenshots and banners of a game
- DEP(LaunchBox Games Database, #Assets: GET /assets, #Asset, #dataset): Get clear logo, banner, device photo and fan art of a platform

### Sources Route
- DEP(LaunchBox Games Database, #Sources: POST /sources/{source_id}/refresh, #SourceEntry, #dataset): Match an entry's file name through Files.xml and its alternate names when the IGDB title search finds nothing
- DEP(LaunchBox Games Database, #Sources: POST /sources/{source_id}/refresh, #SourceEntry, #dataset): Turn a MAME set name such as sf2 into the full title through Mame.xml before the title search

## Switch title database

The dataset `blawar/titledb`, which lists every Switch title ID with its name, and for each game its update versions and DLC title IDs. RomM downloads it in a scheduled task. It is what tells a Switch base game, update and DLC apart and ties them together.

### Library Route
- DEP(Switch title database, #Library: POST /library, #GameRelease, #Game, #dataset): Turn the title ID read from a Switch file into the game and its region
- DEP(Switch title database, #Library: POST /library/{item_id}/releases, #GameRelease, #dataset): Confirm that an update's title ID and version belong to the base game
- DEP(Switch title database, #Library: POST /library/{item_id}/dlc, #GameDlc, #dataset): Name a DLC from its title ID and confirm the base game it belongs to

### Sources Route
- DEP(Switch title database, #Sources: POST /sources/{source_id}/refresh, #SourceEntry, #dataset): Match an entry whose name carries a title ID in brackets, and set its content type to game, update or DLC from the ID

## Sony serial indexes

Lists that map a PlayStation disc serial such as `SLUS-01234` to a title, for PS1, PS2 and PSP. RomM ships them as fixture files (`ps1_serial_index.json` and others).

### Sources Route
- DEP(Sony serial indexes, #Sources: POST /sources/{source_id}/refresh, #SourceEntry, #dataset): Match an entry that is named by its serial to a title before the title search

### Library Route
- DEP(Sony serial indexes, #Library: POST /library/{item_id}/releases, #GameRelease, #dataset): Name the region and title of a disc from the serial read from the file, when no hash matches, such as for a CHD

## Internet Archive

The item metadata API of archive.org (`https://archive.org/metadata/{identifier}`). It lists every file of an item with its name, size, MD5, SHA-1 and CRC32, and needs no account for a public item.

### Sources Route
- DEP(Internet Archive, #Sources: POST /sources, #Source, #SourceEntry, #public-api): List the files of an item, with sizes and hashes, when the user adds the item's address as a source
- DEP(Internet Archive, #Sources: POST /sources/{source_id}/refresh, #SourceEntry, #public-api): Read the file list of the item again

## libretro thumbnails

A public set of box art, title screens and screenshots, named after No-Intro and Redump entries. Because the names are dump names, an image is of the exact regional release. RomM uses it as one more image provider.

### Assets Route
- DEP(libretro thumbnails, #Assets: GET /assets, #Asset, #dataset): Get the box art of the exact regional release of a game, by the dump name of the release

## rom-converto

Not needed for the first version. It is the tool RomM uses to convert game files between formats, such as bin and cue to CHD, ISO to RVZ, and decrypting 3DS and Wii U dumps (`backend/adapters/services/rom_converto.py` in RomM). It would serve the future conversion capabilities at the end of [games-api-capabilities.md](games-api-capabilities.md), so it has no DEP line yet.

RomM also runs its `info` command to read a title ID or serial from a file, on the same platforms Sigil reads plus the DS and the Xbox consoles. Sigil covers every platform this note identifies by title ID, so rom-converto would be needed for identification only if Sigil turns out not to read one of them.

## Archive readers

Libraries that read zip and 7z files, such as Python's `zipfile` and `py7zr`. RomM uses the same pair. Where the unpacking runs is open, because the file is in the Storage API's hands and may be several gigabytes.

### Library Route
- DEP(Archive readers, #Library: POST /library, #GameFile, #library): Unpack an archive from a source or an upload, so files are stored in the form the hash lookup reads, except MAME zips
- DEP(Archive readers, #Library: POST /library/{item_id}/releases, #GameFile, #library): Unpack the archive of an added release or update
- DEP(Archive readers, #Library: POST /library/{item_id}/dlc, #GameFile, #library): Unpack the archive of a DLC

## Identification by platform

Two different things are identified at two different times. A **source entry** is identified when a source is indexed, from its name alone, because indexing never opens a file. A **release or DLC** is identified after the file is acquired, from the file itself.

### Source entries

Each row names the third parties in the order they are asked. The next one is asked only when the one before finds nothing. "Own code" means a rule on the name that needs no third party. An ID the feed itself supplies, such as an IGDB ID, is used before everything in the table.

| Platforms | 1. Turn the name into a title or ID | 2. Find the game | 3. Fallback | Game, update or DLC | Region and version |
|---|---|---|---|---|---|
| Cartridge consoles and handhelds up to DS | Own code: strip the bracketed tags | IGDB title and alternative title search on the platform | LaunchBox Games Database `Files.xml`, then Playmatch if adopted | Always a game | Own code: the No-Intro tags of the name |
| Disc consoles: Saturn, Dreamcast, GameCube, Wii | Own code: strip the bracketed tags | IGDB | LaunchBox Games Database `Files.xml` | Always a game | Own code: the Redump tags, including the disc number |
| PS1, PS2, PSP | Sony serial indexes when the name is or holds a serial; else own code strips the tags | IGDB | LaunchBox Games Database `Files.xml` | Always a game | Sony serial indexes: the serial prefix gives the region; else the tags |
| Switch | Switch title database when the name holds a title ID in brackets; else own code strips the tags | IGDB | LaunchBox Games Database `Files.xml` | Switch title database from the title ID; else own code on tags such as `[UPD]`, `[DLC]` and `[v65536]` | Switch title database and the version tag |
| 3DS | Own code: strip the tags | IGDB | LaunchBox Games Database `Files.xml` | Own code: a title ID in the name whose high half is `0004000E` is an update and `0004008C` is DLC; else words in the name | Own code: tags |
| Wii U | Own code: strip the tags | IGDB | LaunchBox Games Database `Files.xml` | Own code: a title ID in the name whose high half is `0005000E` is an update and `0005000C` is DLC; else words in the name | Own code: tags |
| Vita, PS3 | Own code: strip the tags and any title ID such as `PCSE00001` or `BLUS30001` | IGDB | LaunchBox Games Database `Files.xml` | Own code: words in the name. The title ID is the same for game, update and DLC, so it does not help | Own code: the title ID prefix gives the region |
| Arcade | LaunchBox Games Database `Mame.xml`: set name to full title | IGDB on the Arcade platform | None | Always a game | None. The set name is the identity |
| PC from a store | Own code: a Steam or GOG ID in the feed or the name | IGDB, which lists the store IDs of a game | Steam, GOG | Steam or GOG: a DLC is its own app ID | None |

An entry that no row resolves stays `unresolved`, and one whose game came from a weak title comparison, or whose content type came from words in the name, is set to `needs_review`.

### Releases, updates and DLC

| Platforms | Evidence | Service or dataset | Updates and DLC |
|---|---|---|---|
| Cartridge consoles and handhelds up to DS | Hash of the unarchived file | Hasheous (No-Intro), ScreenScraper second | None. A revision is its own release |
| Disc consoles: PS1, PS2, Saturn, Dreamcast, GameCube, Wii, PSP | Hash of the disc image, or the SHA-1 stored in a CHD; else the serial or game ID in the header | Hasheous (Redump); Sigil and the Sony serial indexes | None, apart from rare PSP updates |
| Switch | Title ID, version and content type in the file | Sigil, Switch title database | Update and DLC title IDs derive from the base title ID |
| 3DS | Title ID in the file; a hash for cartridge dumps | Sigil; Hasheous (No-Intro) | Update and DLC title IDs share the base ID's low half |
| Wii U | Title ID in the file | Sigil | Own code: the high half of the title ID says base (`00050000`), update (`0005000E`) or DLC (`0005000C`), and the low half is shared with the base |
| Vita, PS3 | Title ID and category in the file's `param.sfo` | Sigil | Own code: game, update and DLC carry the same title ID, and the category field says which one a file is. Whether Sigil returns the category is not checked |
| Arcade | Set name and the hashes of the ROMs in the zip | MAME set list | None. A parent set and a BIOS set may be required |
| PC from a store | Store app ID and build | Steam, GOG | A DLC is its own app ID. A version is a store build |
| PC without a store | Deferred | None | Deferred |

### What RomM does for Wii U, Vita and PS3

RomM does less than this note proposes for these three, as its code at commit `d2734fc` shows:

- **Finding the game:** by searching the metadata providers with the file name, as for every platform. Only the Switch has a title database lookup (`_switch_titledb_entry` in `backend/handler/metadata/base_handler.py`).
- **Title ID:** read from the file by Sigil and rom-converto and stored on the file (`SIGIL_EXTRACT_PLATFORM_SLUGS` and `CONVERTO_PLATFORM_SLUGS`). It is used for save handling, not for finding updates or DLC.
- **Hashes:** PS3 and Wii U files are not hashed at all (`NON_HASHABLE_PLATFORMS` in `backend/handler/filesystem/roms_handler.py`).
- **Game, update or DLC:** decided by the folder the user put the file in. A file under a game's `update` or `dlc` folder gets that category (`category_for_path_parts`). RomM reads a content type from the file only for the Switch (`switch_content_type`), and never checks that an update or DLC belongs to the base game.

So RomM has no dataset of updates and DLC for these platforms either, and none seems to be needed: the title ID in the file ties an update or DLC to its base game, and the file says what kind it is. What stays unverifiable is whether a given update is the latest one.

## Not third parties of the Games API

- **Debrid services, torrents and cloud storage** belong to the Storage API. The Games API only calls the Storage API's Files Route and Torrents Route.
- **Dump databases (No-Intro, Redump)** are reached through Hasheous, not directly.

## Open questions

1. Is Hasheous acceptable as a live dependency, or should the dump database files be imported into a collection of our own? That would change its kind to `#dataset`.
2. Does IGDB title search match enough source entries, or is Playmatch needed?
3. Which platforms can Sigil read, and where is rom-converto needed?
4. Where does unpacking an archive run: in the Games API, in the Storage API, or in a job?
5. In which order are the image sources asked for a game, a platform and a manufacturer? ScreenScraper is the only confirmed source of manufacturer images.
6. Does Sigil return the `param.sfo` category of a Vita or PS3 file, so game, update and DLC can be told apart without the user?
7. ScreenScraper needs an account per user and limits requests per day. Is that acceptable, and does its key live in the Credentials API?
