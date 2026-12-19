# Arcade API

Arcades, sessions, emulators, tools, configurations, the command queue, and each session's WebDAV tree. LikeC4: `Backend.ArcadeAPI`. Design: `docs/arcade-architecture.md`.

## State

Two of the six routes are declared, with their request and result contracts. `start_session` is implemented (`# IMPLEMENTED:`), together with ten of the functions it calls: `find_online_arcades`, `publish_nudge`, `check_firmware_requirements`, `check_tool_selection`, `find_platform_support`, `find_release`, `find_package`, `fill_configuration_defaults`, `check_session_configuration` and `build_session_details`. It cannot run outside the tests yet, because the other functions it calls are still stubs. `check_tool_selection` and `store_new_session` have their steps outlined, and `queue_start_commands` has had its outline since before. They are implemented in the order `start_session` calls them. The Library API client it needs is not generated until that API exists. The Saves API client is the generated `SavesClient`, copied from the Saves API's open pull request as a placeholder until that pull request merges. Every other endpoint is a stub that answers 501. Its body holds the planned steps as comments under a `# STUB:` marker (the implementation-outline stages are STUB, OUTLINED, IMPLEMENTED and REVIEWED). The functions that `start_session` calls are stubbed under `app/services/` with a signature and a docstring only, and each step of `start_session` names the one it uses.

| Route | File | Endpoints |
|---|---|---|
| Arcade Route, called by the Arcade Agent | `app/api/arcade_route.py` | `POST /api/arcades/enroll`, `POST /api/arcades/{arcade_id}/commands/claim`, `POST .../commands/{command_id}/markers`, `POST .../commands/{command_id}/finished` |
| Session Route, called by the Client API | `app/api/session_route.py` | `GET /api/sessions/arcades`, `POST /api/sessions/arcades/enrollment-codes`, `DELETE /api/sessions/arcades/{arcade_id}`, `POST /api/sessions`, `GET /api/sessions`, `GET /api/sessions/{session_id}`, `POST /api/sessions/{session_id}/stop`, `PATCH /api/sessions/{session_id}/configurations`, `POST /api/sessions/{session_id}/actions`, `GET /api/sessions/{session_id}/actions` |

The Emulator, Tools, Configurations and WebDAV Routes are not declared yet.

## Layout

| Path | Holds |
|---|---|
| `app/main.py` | The FastAPI app and its routers. |
| `app/api/` | One file per route. |
| `app/core/settings.py` | Environment settings, on top of `gamer_shared`'s `SharedSettings`. |
| `app/core/runtime.py` | `runtime`, the service's `ServiceRuntime` with the collections of the Arcade Database. Generated clients of other Gamer APIs are added here. `saves_client` is the first, and a call reads `await runtime.saves_client.get_save_slot(save_slot_id, on_behalf_of=user_id)`. |
| `app/models/database/shared_models.py` | `MongoDocument`, and the release types that emulators and tools share (`Release`, `ReleasePackage`, `LaunchSpec`, `FilePlacement`). |
| `app/models/database/emulator_models.py` | `Emulator` and `FirmwareFile`. |
| `app/models/database/tool_models.py` | `Tool`. |
| `app/models/database/session_models.py` | `Arcade`, `EnrollmentCode`, `Session` and `Command`. |
| `app/models/database/configuration_models.py` | The four kinds of configuration (`EmulatorConfiguration`, `HotkeysConfiguration`, `ControllerConfiguration`, `AppearanceConfiguration`). A configuration that Gamer offers to everyone can have `is_system_default`. |
| `app/services/arcades/arcade_methods.py` | `find_online_arcades`, which asks Redis which arcades have an agent subscribed, and `publish_nudge`. Both use `runtime.pubsub`, which is `gamer_shared`'s `RedisPubSub` over the Upstash REST API (`upstash-redis`, as in WatchParty). The agent subscribes over a TCP connection to the same Upstash database. |
| `app/services/sessions/session_methods.py` | `store_new_session` and `queue_start_commands`, which store a new session and queue its start commands. `build_session_details`, which builds the `SessionDetails` that the Session Route returns. `advance_session`, which decides what a session does when one of its commands finishes, and `queue_shutdown_if_idle`, which stops an arcade's shared Gamer environment after its last session. `issue_webdav_token` and `read_webdav_token`, for the bearer token of a session's WebDAV. |
| `app/services/sessions/command_methods.py` | `claim_deadline_for`, which gives a released command its claim deadline, and `expire_unclaimed_commands`, which expires the commands an arcade did not claim in time. `load_procedure_script`, which returns the text of a procedure script that a claimed command carries, with the shared helpers of `gamer_lib.py` put into it. |
| `app/services/emulators/emulator_methods.py` | `find_platform_support`, and `find_default_emulator`, which returns Gamer's default emulator for a platform. |
| `app/services/runners/runner_methods.py` | `find_runner`, which returns the runner that starts a PC game of a given source and platform. |
| `app/services/emulators/firmware_methods.py` | `identify_firmware`, for an uploaded file (still a stub), and `check_firmware_requirements`, for a session start. Both get what they know about firmware from the RetroBIOS client. |
| `app/services/tools/tool_methods.py` | `check_tool_selection`, which checks a tool's options against its `options_schema` with the `jsonschema` package. |
| `app/services/configurations/configuration_methods.py` | `fill_configuration_defaults`, which fills each configuration kind a request left out with Gamer's own default that fits the session, and `check_session_configuration`. |
| `app/services/shared/release_lookup.py` | `find_release` and `find_package`, for the releases that emulators and tools both have. |
| `app/services/clients/retrobios_client.py` | `retrobios_client`, Gamer's client for the RetroBIOS data: `get_emulator_profile` and `get_platform_files` read an emulator's profile, and `ProfileFile.first_failed_check` compares a dump's size and hashes with it. `RETROBIOS_SYSTEMS` maps Gamer's platform slugs to RetroBIOS's system names. It reads files pinned into the image and makes no network call. |
| `app/services/clients/library_client.py` | Temporary stand-in for the calls to the Library API: `get_games`. It is deleted when the generated `gamer_shared.clients.library_client` exists. |
| `app/procedures/` | The procedure scripts that arcades run, one for each command kind, such as `mount.py`, and `gamer_lib.py`, the helpers they share. The scripts have no versions, because the Arcade API sends a script's text with every command. They were copied from the Gamer-Arcade repository on 2026-12-17 (commit aaaa5e8) and are changed here from now on; Gamer-Arcade will test with these files. Ruff skips this folder until then. No "install" script exists yet. |
| `scripts/fetch_retrobios.py` | Downloads the RetroBIOS emulator profiles of one pinned commit into `app/data/retrobios/`, which is not committed. The image build must run it, and so must a developer who wants the test that reads every real profile. |
| `tests/test_routes.py` | Checks that the OpenAPI schema holds exactly the designed routes. |
| `tests/test_start_session.py` | `start_session`, with the database and every helper replaced, one test for each decision of the endpoint. |
| `tests/test_arcade_methods.py` | `find_online_arcades` and `publish_nudge`, with the runtime's pub/sub replaced. |
| `tests/test_firmware_requirements.py` | `check_firmware_requirements` against a small profile, and the RetroBIOS client against every real profile when the data has been fetched. |
| `tests/test_session_helpers.py` | `build_session_details`, `check_session_configuration` and `fill_configuration_defaults`. |
| `tests/test_services.py` | Checks that every function the `start_session` outline names exists and has a docstring, and that every endpoint that sets or enforces a claim deadline names the function it uses. |

The Session Route's contracts are in the shared package, `services/backend/gamer_shared/src/gamer_shared/contracts/arcade_contracts.py`, so that the Client API can import them. The Arcade Route's contracts are in `app/models/contracts/command_contracts.py`, because its only caller is the Arcade Agent, which is written in Rust. They follow version 1 of the arcade contract in the Gamer-Arcade repository (`nyc-design/Gamer-Arcade`, `contract/README.md`), which the agent implements, so change one only with the other. `app/models/contracts/procedure_contracts.py` holds the parameters of each procedure script in that repository's `procedures/`, as of its pull request 17. Each Arcade Route endpoint passes `openapi_extra=NO_GENERATED_CLIENT`, so the generated `gamer_shared.clients.arcade_client.ArcadeClient` holds the Session Route only.

## Online arcades and claim deadlines

The Arcade API is stateless, and nothing calls it on a timer. The design is in `docs/arcade-architecture.md` under "When an arcade is online" and "Claim deadline". In short:

- An arcade is online when its agent is subscribed to the arcade's Redis channel. `find_online_arcades` asks Redis, in `list_arcades` and at the top of `start_session`.
- A released start, apply or action command has a `claim_deadline_at`, `command_claim_timeout_seconds` after its release. End commands and shutdown have none. Which kinds have a deadline, and the 30-second default, are proposals.
- `expire_unclaimed_commands` sets overdue commands to "expired". It is called from `claim_commands`, `get_session`, `list_arcades` and `list_actions`, so a deadline is enforced when the commands are next read.

## Choices made on 2026-12-15, for review

The contract alignment left several items open. They were settled as follows, and each is a proposal until the route that uses it is reviewed.

- A `start_session` request names its launch game in `launch_game_id`, apart from the `other_game_ids` that the session's tree also serves. A launch game whose source is "portable", "repack" or "steam" is a PC game. `find_runner` then picks the runner from that game's source and platform, so the user chooses none, and `emulator_id` is ignored. Any other launch game needs `emulator_id`, and the emulator must run that game's platform. The other games are not checked against the emulator or the runner. Such a session has no firmware check, no save states and no emulator configuration. A tool runs in it when the tool's `runners` list names the runner, or when the tool lists no emulators and no runners. Agreed on 2026-12-17.
- The Credentials API holds the user's Steam login and Tailscale credential, so no arcade asks for either. `start_session` answers 409 for a "steam" game when the user has no Steam login. The claim endpoint adds `steam_token` and `tailscale_auth_key` to command secrets. `app/services/clients/credentials_client.py` is a stand-in until that API has routes. Decided on 2026-12-17.
- A "repack" or "steam" game adds a ninth start command, install, which waits for cache and stream and which launch waits for. It runs the installer once or has Steam download the game, and keeps the result on the arcade. Gamer-Arcade has no install script yet, so `InstallParameters` is provisional.
- A session starts with eight commands: boot, network, mount, cache, configure, stream, apply and launch. Network and mount wait for boot. Cache, configure and stream wait for mount. Apply waits for stream. Launch waits for cache, configure and apply. No command waits for network.
- The cache command stores every downloaded file that has a hash and never changes in the arcade's package store, so a later session does not download it again: emulator packages, tool packages, game files (ordinary ROMs too) and firmware files. Saves, states, configurations and captures are never stored there. Each arcade has a budget, `cache_budget_gb`, and the files used longest ago are removed past it. Agreed on 2026-12-17. No route sets the budget yet.
- The Arcade API stores no user preference for configurations. Which configuration a user prefers is kept by the Client API, and the Session Builder puts it into the `start_session` request. A kind that the request leaves out gets Gamer's own default, a configuration with `is_system_default` that fits the session's emulator and platform, and stays empty when there is none. Decided on 2026-12-18.
- An arcade can play several sessions at once, in one shared Gamer environment. The arcade side has not built or tested two sessions at once yet.
- A session's games may be on any platforms. The game launched is the first one whose platform the emulator runs, and its platform is the session's platform.
- A session can hold several save slots, at most one for each of its games.
- Firmware requirements come from RetroBIOS's data (`database.json` and its emulator profiles), read by Gamer's own adapter, not from a list in Gamer. The upload steps follow RomM's. A file is identified at upload, and `start_session` compares the stored results.
- `start_session` refuses a save slot before it checks any slot out in two cases. It answers 409 when the Saves API reports one of the chosen slots as `checked_out`, because another session holds it. It answers 422 when a slot of the launch game has a `required_emulator` that is not the session's emulator, which is always so for a PC game. `required_emulator` is compared with the emulator's ID in Gamer; the Saves API's pull request does not say which name it holds, so this is an assumption. A slot of another game is not checked, because the session only places its files.
- The session stores what each checkout returns: the base version and hash, the native paths, the save's stored file, the in-game clock and when the checkout expires. Nothing renews a checkout yet.
- A save checkout returns the slot's current version and its hash, which the session stores and sends back at finalize, so the Saves API can mark a branch. It also returns the save's native paths, at which the WebDAV Route serves the save's files and at which changes to the save are watched. For a save of the launch game the paths are those of the session's emulator. For a save of another game they are those of the default emulator of that game's platform (`find_default_emulator`, the emulator whose `PlatformSupport` has `is_default`), even though the session does not run that emulator, so the path of a save does not depend on the session and the user can import the save by hand. For a save of a PC game the Saves API takes the paths from the Ludusavi Manifest.
- The web app gets a one-time enrollment code from `create_enrollment_code`. A code is stored in `enrollment_codes` and expires after `enrollment_code_ttl_seconds`. `remove_arcade` revokes an agent.
- A session's WebDAV token lasts for the whole session. It is derived from the session's ID and a server key and is not stored.
- `SessionDetails.connection` carries what a player's client needs: the pairing PIN, the port, the local address, and the tailnet name and addresses.
- `SESSION_ACTIONS` in `procedure_contracts.py` lists the four actions that belong to the session: `screenshot`, `save_replay`, `list_windows` and `place_window`. An emulator or tool action with a key runs the `shortcut` procedure. A tool action without a key answers 422.
- `LaunchSpec` has no setup arguments and no stop method, because the launch and stop procedures support neither.
- The replay buffer holds `replay_buffer_seconds`. Sound settings are not exposed to clients yet.

## Commands

Run from the repository root, which is the uv workspace:

```bash
uv sync --all-packages
cd services/backend/arcade_api && uv run pytest
cd services/backend && uvx ruff check . && uvx ruff format --check .
uv run python services/backend/scripts/generate_clients.py --check   # from the repository root; run without --check after changing a Session Route endpoint
```
