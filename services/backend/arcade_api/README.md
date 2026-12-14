# Arcade API

Arcades, sessions, emulators, tools, configurations, the command queue, and each session's WebDAV tree. LikeC4: `Backend.ArcadeAPI`. Design: `docs/arcade-architecture.md`.

## State

Two of the six routes are declared, with their request and result contracts. Every endpoint is a stub that answers 501. Its body holds the planned steps as comments under a `# STUB:` marker (the implementation-outline stages are STUB, OUTLINED, IMPLEMENTED and REVIEWED). The functions that `start_session` calls are stubbed under `app/services/` with a signature and a docstring only, and each step of `start_session` names the one it uses.

| Route | File | Endpoints |
|---|---|---|
| Arcade Route, called by the Arcade Agent | `app/api/arcade_route.py` | `POST /api/arcades/enrol`, `POST /api/arcades/{arcade_id}/commands/claim`, `POST .../commands/{command_id}/markers`, `POST .../commands/{command_id}/finished` |
| Session Route, called by the Client API | `app/api/session_route.py` | `GET /api/sessions/arcades`, `POST /api/sessions`, `GET /api/sessions`, `GET /api/sessions/{session_id}`, `POST /api/sessions/{session_id}/stop`, `PATCH /api/sessions/{session_id}/configurations`, `POST /api/sessions/{session_id}/actions`, `GET /api/sessions/{session_id}/actions` |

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
| `app/models/database/session_models.py` | `Arcade`, `Session` and `Command`. |
| `app/models/database/configuration_models.py` | The four kinds of configuration (`EmulatorConfiguration`, `HotkeysConfiguration`, `ControllerConfiguration`, `AppearanceConfiguration`) and `ConfigurationDefaults`. |
| `app/services/sessions/session_progress.py` | `advance_session`, which decides what a session does when one of its commands finishes, and `queue_shutdown_if_idle`, which stops an arcade's shared Gamer environment once no session needs it. |
| `app/services/sessions/session_commands.py` | `store_new_session` and `queue_start_commands`, which store a new session and queue its six start commands. |
| `app/services/sessions/session_details.py` | `build_session_details`, which builds the `SessionDetails` that the Session Route returns. |
| `app/services/arcades/` | `find_online_arcades` (`arcade_status.py`), which asks Redis which arcades have an agent subscribed, and `publish_nudge` (`arcade_nudge.py`). |
| `app/services/sessions/command_deadlines.py` | `claim_deadline_for`, which gives a released command its claim deadline, and `expire_unclaimed_commands`, which expires the commands an arcade did not claim in time. |
| `app/services/clients/library_client.py` | Temporary stand-in for the calls to the Library API: `get_games`. It is deleted when the generated `gamer_shared.clients.library_client` exists. |
| `app/services/clients/saves_client.py` | Temporary stand-in for the calls to the Saves API: `get_save_slot`, `check_out_save_slot` and `release_save_checkout`. It is deleted when the generated `gamer_shared.clients.saves_client` exists. |
| `app/services/shared/release_lookup.py` | `find_release` and `find_package`, for the releases that emulators and tools both have. |
| `app/services/emulators/emulator_support.py` | `find_platform_support` and `find_missing_firmware`. |
| `app/services/tools/tool_selection.py` | `check_tool_selection`. |
| `app/services/configurations/session_configurations.py` | `fill_configuration_defaults` and `check_session_configuration`. |
| `tests/test_routes.py` | Checks that the OpenAPI schema holds exactly the designed routes. |
| `tests/test_services.py` | Checks that every function the `start_session` outline names exists and has a docstring, and that every endpoint that sets or enforces a claim deadline names the function it uses. |

The Session Route's contracts are in the shared package, `services/backend/gamer_shared/src/gamer_shared/contracts/arcade_contracts.py`, so that the Client API can import them. The Arcade Route's contracts are in `app/models/contracts/command_contracts.py`, because its only caller is the Arcade Agent, which is written in Rust. They follow version 1 of the arcade contract in the Gamer-Arcade repository (`nyc-design/Gamer-Arcade`, `contract/README.md`), which the agent implements, so change one only with the other. `app/models/contracts/procedure_contracts.py` holds the parameters of each procedure script in that repository's `procedures/`, as of its pull request 17. Each Arcade Route endpoint passes `openapi_extra=NO_GENERATED_CLIENT`, so the generated `gamer_shared.clients.arcade_client.ArcadeClient` holds the Session Route only.

## Online arcades and claim deadlines

The Arcade API is stateless, and nothing calls it on a timer. The design is in `docs/arcade-architecture.md` under "When an arcade is online" and "Claim deadline". In short:

- An arcade is online when its agent is subscribed to the arcade's Redis channel. `find_online_arcades` asks Redis, in `list_arcades` and at the top of `start_session`.
- A released start, apply or action command has a `claim_deadline_at`, `command_claim_timeout_seconds` after its release. End commands and shutdown have none. Which kinds have a deadline, and the 30-second default, are proposals.
- `expire_unclaimed_commands` sets overdue commands to "expired". It is called from `claim_commands`, `get_session`, `list_arcades` and `list_actions`, so a deadline is enforced when the commands are next read.

## Commands

Run from the repository root, which is the uv workspace:

```bash
uv sync --all-packages
cd services/backend/arcade_api && uv run pytest
cd services/backend && uvx ruff check . && uvx ruff format --check .
uv run python services/backend/scripts/generate_clients.py --check   # from the repository root; run without --check after changing a Session Route endpoint
```
