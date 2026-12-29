# Gamer

Gamer plays emulated and PC games on the user's own machines or on cloud GPU VMs, and streams them to the user. The user builds a session in the web app. The backend then tells an Arcade Agent on the chosen host to mount the session's files, launch the emulator and stream it with Punktfunk.

The project is in the design phase: user flows, then the LikeC4 model, then database models, endpoints and contracts. On `main`, every backend service is a scaffold that only answers `GET /healthz`, and the frontend is a scaffold too. The routes of the Arcade API and the Saves API are developed on the branches `arcade-api` and `saves-api`, whose pull requests replace the scaffolds of those two services. `docs/gamer-tree.md` has the status of each service.

## Where things are

- `docs/user-flows.md`: the user flows in Mermaid. The LikeC4 model follows them.
- `docs/arcade-architecture.md`: the arcade design (Arcade Agent, session WebDAV, signed command scripts, saves). Research behind it: `docs/research/`. `docs/runtime-architecture.md` is the older design that this document replaces.
- `docs/gamer-tree.md`: the planned file tree and the status of each service. `services/` is scaffolded from it, one README per service. Each service also has a `docs/` folder for documents about that service alone; documents about several services go in the root `docs/`.
- `services/frontend`: the React web app (Vite, TypeScript, pnpm, Biome). Run `pnpm typecheck`, `pnpm check` and `pnpm build` there after a frontend change.
- `.likec4/`: the canonical architecture model, at route level, with `endpoint` elements inside a route once its API declares them (the Saves API so far). An endpoint's identifier is the route function's name. The model on `main` was copied from the branches `arcade-api` and `saves-api` on 2026-12-23, so a service branch merges `main` instead of rebasing onto it. `specs/` holds element kinds, `models/<system>/` has one folder per API with one route per file, and `views/` holds structure, per-API and `flows/` views. Validate with `likec4 validate --json .likec4`. Descriptions are single-quoted strings, so an apostrophe such as "tool's" ends the string early and causes parse errors.
- `services/backend/<api>/app/models/database_models.py`: Pydantic database models (MongoDB documents), mirrored by collections in `.likec4/models/database/`. The Arcade API splits them by area into `app/models/database/<area>_models.py`.

## Conventions

- RomM is close to 1:1 with Gamer. Check how RomM does something before designing it here, and copy its code when that is valuable; see `docs/romm-reference.md`.
- Python services use FastAPI, Pydantic and uv; run `uvx ruff check` and `uvx ruff format --check` on Python changes.
- Keep `docs/`, the LikeC4 model and the database models in step when one of them changes.
- Tasks are tracked with Backlog.md on the `backlog` branch, checked out at `/workspaces/worktrees/backlog/Gamer`; read the backlog-md skill before working on a task.
- Each service has a task note `<api>-tasks.md` under `.vnoc/nodes/`. A task is one line `- CAP(<consumer>, #<Route>: <METHOD /path>, #<DatabaseModel>): <text>`, which TodoForge filters by consumer, endpoint and object; a task without an endpoint has `#unmapped`. Use no checkbox, no parentheses inside the metadata and no `@word` in the text, because each breaks TodoForge's parsing.
- The mobile wireframes in `.excalidraw/mobile/` follow the capability-map skill. A callout is a text element whose first line is `CAP: <endpoint>`, and `python3 ~/.agents/skills/capability-map/cap_callouts.py <Client API task note>` fills the lines under it from the note and fails when a CAP line of a page is in no callout. The user leaves review comments as text boxes that start with `COMMENT:`, which the same command prints. Draw new elements by hand or from the shared library (excalidraw-library skill).
- V-NOC notes are in `.vnoc/`, initialized without source markers (`ids = none`), so attach notes with `vnoc doc new --no-marker`.
- The repository root is a uv workspace (`uv sync --all-packages`); a new service is added to `members` and to `[tool.ruff] src` in the root `pyproject.toml`, and runs its tests with `uv run pytest` from its own folder.
- A service follows WatchParty-Link's layout (`app/api/<name>_route.py`, `app/core/`, `app/models/`, `app/services/`, `tests/test_routes.py`), and the contracts of a route that another Gamer API calls live in `services/backend/gamer_shared/src/gamer_shared/contracts/<api>_contracts.py`. Contracts of a route that only an outside caller uses, such as the Arcade Route for the Rust agent, stay in the service under `app/models/contracts/`.
- Each endpoint carries one stage marker comment above its decorators (`# STUB:`, `# OUTLINED:`, `# IMPLEMENTED:`, `# REVIEWED:` plus the function name). Only the user moves a function to OUTLINED or REVIEWED.
- A step comment names the function it calls in backticks, such as `publish_nudge`, and that function is stubbed under `app/services/<area>/`. A helper returns data or a reason, and the route decides the HTTP status.
- `.gitignore` ignores every folder named `games/`, `saves/` or `roms/`, at any depth, so do not give a source folder one of those names.
- The Arcade Agent, the Gamer image and the procedure scripts are in the repository `nyc-design/Gamer-Arcade`. Its `contract/README.md` is the wire contract that `arcade_api/app/models/contracts/command_contracts.py` and `procedure_contracts.py` follow; change them only together.
- Clients for Gamer's own APIs are generated into `gamer_shared/clients/` by `services/backend/scripts/generate_clients.py` and are never written by hand. Rerun the script after changing a route that another Gamer API calls; a route only a non-Gamer caller uses passes `openapi_extra=NO_GENERATED_CLIENT` and keeps its contracts in its own API. The files in `arcade_api/app/services/clients/` are temporary stand-ins for APIs that have no routes yet.
- `services/backend/gamer_shared` is a port of WatchParty-Link's `watchparty_shared` (settings, cache, auth, transports, middleware, MongoDB, pagination). Keep it close to that package; its README lists what the port changed and what is still undecided. Its tests run with `uv run pytest` from its own folder.
