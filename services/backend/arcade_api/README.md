# Arcade API

Arcades, sessions, emulators, tools, configurations and the command queue. The Arcade API decides everything an arcade does and tells the Arcade Agent through signed commands (`docs/arcade-architecture.md`). The agent itself is in the repository `nyc-design/Gamer-Arcade`.

Every endpoint of this service is a stub: a typed route function that answers 501, marked `# STUB: function_name`. The 80 endpoints are in 10 route files under `app/api/`, and `tests/test_routes.py` lists each one. The contracts are empty classes in `gamer_shared/contracts/arcade_contracts/`, except those of the Agent Route, which are in `app/models/contracts/agent_contracts.py`. The database models have their fields and are split by area in `app/models/database/`, whose `__init__.py` lists the files. Shipped definitions of emulators and tools are not stored: the database holds what a user adds to them. No endpoint has an auth dependency yet.

The endpoints and what each consumer uses them for are in the capability note `.vnoc/nodes/N4/23T3MW9QZWR8Z6FWTW8CJT1GN4/arcade-api-capabilities.md`. The LikeC4 model in `.likec4/models/backend/arcade-api/` has one element per endpoint, named after the route function.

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
