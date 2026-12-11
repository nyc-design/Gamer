# RomM as Gamer's reference project

[RomM](https://github.com/rommapp/romm) is a self-hosted ROM manager and player. It does nearly everything Gamer sets out to do. It keeps a game library with metadata, stores saves, states and firmware per user, launches emulators, and streams them. The two projects differ mainly in deployment architecture, and each has features the other lacks.

**Rule for every design step.** Whenever you design part of Gamer, look at how RomM does the same thing first. This covers the LikeC4 architecture, database models, endpoints, contracts and UI. Borrow what fits. Then write down where Gamer deliberately differs and why, either in the design doc for that area or in the LikeC4 element's description.

**License.** RomM is AGPL-3.0. Learn from its designs, data models and edge cases, but do not copy its code into Gamer.

## How the two projects differ

| | RomM | Gamer |
|---|---|---|
| Deployment | One self-hosted container next to the user's files, plus an optional streaming container on the same Docker host | Several cloud APIs, with games played on the user's own machines or on cloud GPU VMs |
| Database | SQL (MariaDB, MySQL or PostgreSQL) through SQLAlchemy and Alembic | MongoDB, one database per API |
| Files | A local library directory, served by nginx `X-Accel-Redirect` | Object storage and cloud providers, reached through presigned URLs and a per-session WebDAV (see [runtime-architecture.md](runtime-architecture.md)) |
| Playing | EmulatorJS in the browser, or streaming from a "webstation" container that RomM's broker drives | A Runtime Agent on a Windows, macOS or Linux host runs native emulators, and Punktfunk streams them |
| Only in RomM | Metadata from 10+ providers, netplay, save sync for handhelds and RetroArch, feeds, collections, RetroAchievements | |
| Only in Gamer | | Runtimes on the user's own hardware, PC and Steam games, session tools such as clock spoofing, storage spread across cloud providers |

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
| Runtimes and their command queue | `backend/models/device.py`, and the device install queue in section 9 of `docs/BACKEND_ARCHITECTURE.md` |
| Play time | `backend/models/play_session.py` |
| WebDAV for emulators | `/api/sync/retroarch`, in section 7.7 of `docs/BACKEND_ARCHITECTURE.md` |
