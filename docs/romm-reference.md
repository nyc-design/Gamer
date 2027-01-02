# RomM as Gamer's reference project

[RomM](https://github.com/rommapp/romm) is a self-hosted ROM manager and player. It does nearly everything Gamer sets out to do. It keeps a game library with metadata, stores saves, states and firmware per user, launches emulators, and streams them. The two projects differ mainly in deployment architecture, and each has features the other lacks.

**Rule for every design step.** Whenever you design part of Gamer, look at how RomM does the same thing first. This covers the LikeC4 architecture, database models, endpoints, contracts and UI. Borrow what fits. Then write down where Gamer deliberately differs and why, either in the design doc for that area or in the LikeC4 element's description.

**Copying code.** Gamer is a personal project, so copy RomM code when it is valuable rather than rewriting it. RomM is AGPL-3.0, which only adds obligations if Gamer is later distributed or offered as a service to other people. Note the RomM source path in a comment above copied code, so it can be found again if that changes.

## How the two projects differ

| | RomM | Gamer |
|---|---|---|
| Deployment | One self-hosted container next to the user's files, plus an optional streaming container on the same Docker host | Several cloud APIs, with games played on the user's own machines or on cloud GPU VMs |
| Database | SQL (MariaDB, MySQL or PostgreSQL) through SQLAlchemy and Alembic | MongoDB, one database per API |
| Files | A local library directory, served by nginx `X-Accel-Redirect` | Object storage and cloud providers, reached through presigned URLs and a per-session WebDAV (see [arcade-architecture.md](arcade-architecture.md)) |
| Playing | EmulatorJS in the browser, or streaming from a "webstation" container that RomM's broker drives | An Arcade Agent on a Windows, macOS or Linux host runs native emulators, and Punktfunk streams them |
| Only in RomM | Metadata from 10+ providers, netplay, save sync for handhelds and RetroArch, feeds, collections, RetroAchievements | |
| Only in Gamer | | Arcades on the user's own hardware, PC and Steam games, session tools such as clock spoofing, storage spread across cloud providers |

## Where to look in RomM

Paths are relative to the RomM repository root. They were checked against commit `3e6d9af` (2026-12-11). A research clone usually lives at `/workspaces/research/romm`.

| Gamer concept | RomM code |
|---|---|
| Overall backend design | `docs/BACKEND_ARCHITECTURE.md`, `docs/FRONTEND_ARCHITECTURE.md` |
| Games, game files, per-user game state | `backend/models/rom.py` (`Rom`, `RomFile`, `RomUser`) |
| Platforms and platform slugs | `backend/models/platform.py`, `backend/utils/platform_slugs.py` |
| Firmware and BIOS | `backend/models/firmware.py` |
| Save slots and save versions | `backend/models/channel.py` (a playthrough), `backend/models/snapshot.py` (versions), `backend/handler/snapshots/` |
| Save and state files, memory cards | `backend/models/assets.py` (`Save`, `State`, `MemoryCard`) |
| Sigil (save identity and native/neutral conversion) | `backend/adapters/services/sigil*.py`; the library is [rommapp/argosy-sigil](https://github.com/rommapp/argosy-sigil) |
| Emulators, their capabilities and settings | `backend/handler/streaming/config.py`, `backend/handler/streaming/capabilities.py`, the `emulatorjs` section of `backend/config/config_manager.py` |
| Streaming sessions and launch | `backend/handler/streaming/` (`launch.py`, `lifecycle.py`, `session_store.py`, `saves.py`) |
| Arcades and their command queue | `backend/models/device.py`, and the device install queue in section 9 of `docs/BACKEND_ARCHITECTURE.md` |
| Play time | `backend/models/play_session.py` |
| WebDAV for emulators | `/api/sync/retroarch`, in section 7.7 of `docs/BACKEND_ARCHITECTURE.md` |

## What Gamer has taken from RomM

Recorded on 2026-12-11, for the route-level LikeC4 model and the Saves and Arcade API database models.

- **Command claim.** RomM's device install queue moves pending requests to "taken" in one transaction and returns every request a device holds on each claim. Gamer's Arcade Route uses the same claim, so an agent that lost a response or restarted gets its commands back. A retried report that answers `404` counts as handled.
- **Save slots and versions.** A Gamer save slot is a RomM channel: a playthrough. A save version is a RomM snapshot: immutable, with a parent and one Sigil save unit (neutral where Sigil defines a neutral form, native otherwise). Identical files create no version, and a kept version is never pruned. Gamer differs in three ways. A slot is pinned to a branch and a version carries a branch identifier (rule 15 of `docs/api-conventions.md`). Versions are compared by the hash of all their files, so a change of the in-game clock alone is a new version. A save travels as RomM's converted save does, as one raw file or one ZIP with paths relative to the emulator's save root (rules 21 to 24).
- **Shared memory cards.** RomM keeps a PS2 or GameCube card per user and emulator rather than per game. Gamer has no shared card: a save slot is of one game, and a card that a session gets holds that game alone, as Sigil's per-game unit does.
- **Slot not pinned to a game file.** A RomM channel records its target file's hash, because a save may not load in another region or revision. A Gamer slot belongs to a game and not to one release. The facts of the ROM a session plays, such as its file name and title identifier, come with each checkout (rule 23), because one game can have releases with different title identifiers.
- **Leases.** RomM bounds how long a step can hold a streaming container (`HOLD_CEILING_SECONDS`). Gamer's save checkout has a lease that the Arcade API renews, so a dead arcade cannot hold a slot.
- **Emulator capabilities.** RomM describes what each emulator can do per platform: save slots, autosave, memory card and disc swap. It also names the libretro core per platform and verifies firmware by hash. Gamer's `emulators` collection keeps the same per-platform facts, and adds packages for each OS and CPU.
- **Releases as lists of files.** A RomM `Rom` has several `RomFile` rows, each with a category such as game, update or DLC. A Gamer release is likewise a list of files with roles. Gamer differs in that an update makes a new release instead of joining the existing one, so an older version stays playable. See the note "Games API database models" on `services/backend/games_api`.
- **Generated playlists.** RomM adds an `.m3u` to a multi-disc download when the files hold discs and no playlist (`backend/utils/m3u.py`). The Games API generates the same playlist, so the files a session receives are ready to play.
- **Hashing inside archives.** RomM hashes the files inside a zip, 7z or tar, because dump databases list unarchived hashes, and it reads the stored SHA-1 of a CHD (`backend/handler/filesystem/roms_handler.py`). Gamer stores such a file unpacked, and keeps a MAME set zipped.
- **Platform slugs.** Gamer uses RomM's universal platform slugs (`nds`, `ngc`, `switch`) as the platform key across APIs.

These RomM designs are not applied yet, and their Gamer design steps should start from them:

- **Presence.** RomM keeps device presence in Redis with a 90-second expiry, refreshed every 30 seconds, instead of writing to the database. This belongs to the arcades model.
- **Launch phases and termination.** RomM reports launch phases over a socket and records who ended a streaming session and why. This belongs to the sessions model.
- **Retention.** RomM keeps each channel's newest N snapshots and prunes old ones in a task. Gamer's save versions need the same policy.
- **Play sessions.** RomM records play time per game and device, and aggregates it into stats.
