# Client API

Backend-for-frontend. The Client API is the only API the web app calls. Each route forwards to the internal API that owns the data, and passes the signed-in user on as the `X-User-Id` header.

This service is a scaffold. `app/main.py` serves only the public health check `GET /healthz`. No route, contract or database model is declared yet.

Planned routes: Session, Configurations, Library, Search, Games and Saves routes (`docs/gamer-tree.md`).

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
