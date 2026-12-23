# Arcade API

Arcades, sessions, emulators, tools, configurations and the command queue. The Arcade API decides everything an arcade does and tells the Arcade Agent through signed commands (`docs/arcade-architecture.md`). The agent itself is in the repository `nyc-design/Gamer-Arcade`.

On `main` this service is a scaffold. `app/main.py` serves only the public health check `GET /healthz`. `app/api/session_route.py` and `app/api/arcade_route.py` each declare a router without endpoints. No contract or database model is declared yet. The routes are being built on the branch `arcade-api` (pull request 29), which replaces these files when it merges.

Planned routes: Session Route and Arcade Route (`docs/gamer-tree.md`). The LikeC4 model in `.likec4/models/backend/arcade-api/` also has Emulator, Tools, Configurations and WebDAV routes.

## Layout

The layout is the one every Gamer backend service uses (see the root `AGENTS.md`).

| Path | What goes there |
|---|---|
| `app/main.py` | The FastAPI app. Each router in `app/api/` is included here. |
| `app/core/runtime.py` | `Settings` (the shared settings plus this service's own) and `runtime`, the one `ServiceRuntime` everything else imports. |
| `app/api/<name>_route.py` | One file per route, holding that route's endpoints. Each endpoint carries a stage marker comment such as `# STUB: function_name`. |
| `app/models/` | Database models, and the contracts of routes that only an outside caller uses. Contracts of routes another Gamer API calls go in `gamer_shared/contracts/`. |
| `app/services/<area>/` | The helper functions the endpoints call. |
| `docs/` | Longer documents about this service, one topic per file. |
| `tests/test_routes.py` | Route tests. `tests/conftest.py` replaces remote token verification. |

## Run and test

Run these from this folder, after `uv sync --all-packages` at the repository root.

```sh
uv run pytest
uv run hypercorn app.main:app --reload
```

Starting the service needs `ZITADEL_ISSUER`, `ZITADEL_PROJECT_ID`, `ZITADEL_CLIENT_ID` and `ZITADEL_CLIENT_SECRET`, because `lifespan()` in `app/main.py` warms the token verifier. `services/backend/gamer_shared/README.md` describes the shared settings.
