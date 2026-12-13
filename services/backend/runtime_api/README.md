# Runtime API

Runtimes, sessions, emulators, tools, configurations, the command queue, and each session's WebDAV tree. LikeC4: `Backend.RuntimeAPI`. Design: `docs/runtime-architecture.md`.

## State

Two of the six routes are declared, with their request and result contracts. Every endpoint is a stub that answers 501. Its body holds the planned steps as comments under a `# STUB:` marker (the implementation-outline stages are STUB, OUTLINED, IMPLEMENTED and REVIEWED).

| Route | File | Endpoints |
|---|---|---|
| Runtime Route, called by the Runtime Agent | `app/api/runtime_route.py` | `POST /api/runtimes/{runtime_id}/commands/claim`, `POST .../commands/{command_id}/markers`, `POST .../commands/{command_id}/finished` |
| Session Route, called by the Client API | `app/api/session_route.py` | `GET /api/sessions/runtimes`, `POST /api/sessions`, `GET /api/sessions`, `GET /api/sessions/{session_id}`, `POST /api/sessions/{session_id}/stop`, `PATCH /api/sessions/{session_id}/configurations`, `POST /api/sessions/{session_id}/actions`, `GET /api/sessions/{session_id}/actions` |

The Emulator, Tools, Configurations and WebDAV Routes are not declared yet.

## Layout

| Path | Holds |
|---|---|
| `app/main.py` | The FastAPI app and its routers. |
| `app/api/` | One file per route. |
| `app/core/settings.py` | Environment settings. |
| `app/models/database/shared_models.py` | `MongoDocument`, and the release types that emulators and tools share (`Release`, `ReleasePackage`, `LaunchSpec`, `FilePlacement`). |
| `app/models/database/emulator_models.py` | `Emulator` and `FirmwareFile`. |
| `app/models/database/tool_models.py` | `Tool`. |
| `app/models/database/session_models.py` | `Runtime`, `Session` and `Command`. |
| `app/models/database/configuration_models.py` | The four kinds of configuration (`EmulatorConfiguration`, `HotkeysConfiguration`, `ControllerConfiguration`, `AppearanceConfiguration`) and `ConfigurationDefaults`. |
| `app/services/sessions/session_progress.py` | `advance_session`, which decides what a session does when one of its commands finishes, and `queue_shutdown_if_idle`, which stops a runtime's shared Gamer environment once no session needs it. |
| `tests/test_routes.py` | Checks that the OpenAPI schema holds exactly the designed routes. |

The Session Route's contracts are in the shared package, `services/backend/gamer_shared/src/gamer_shared/contracts/runtime_contracts.py`, so that the Client API can import them. The Runtime Route's contracts are in `app/models/contracts/command_contracts.py`, because its only caller is the Runtime Agent, which is written in Rust.

## Commands

Run from the repository root, which is the uv workspace:

```bash
uv sync --all-packages
cd services/backend/runtime_api && uv run pytest
cd services/backend && uvx ruff check . && uvx ruff format --check .
```
