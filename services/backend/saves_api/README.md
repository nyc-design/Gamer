# Saves API

`app/api/saves_route.py` declares 16 operations for slots, version history, file transfers and session checkouts. `app/api/captures_route.py` declares six operations for screenshots and videos. Captures belong to a playthrough but do not require save finalization. The database models are in `app/models/database_models.py`.

Both routers are stubs. Authorized, valid calls return HTTP 501 with `{"detail":"Not implemented"}`. No request reads or writes save storage.

`app/core/runtime.py` creates the shared `ServiceRuntime` with `SERVICE_NAME` defaulting to `saves-api`. Before importing the service, configure `ZITADEL_ISSUER`, `ZITADEL_PROJECT_ID`, `ZITADEL_CLIENT_ID` and `ZITADEL_CLIENT_SECRET`. Set `ZITADEL_SERVICE_IDENTITIES` to a JSON object mapping trusted service subject IDs to service names. `lifespan()` in `app/main.py` warms the token verifier on startup and closes runtime resources on shutdown.

Every operation under `/api` requires a service bearer token and `X-User-Id`. The dependencies in `app/api/__init__.py` require `SAVES_READ` for GET and `SAVES_WRITE` for mutations. Missing or untrusted credentials return 401. Insufficient permissions return 403. A permitted service that omits the acting user or supplies a blank header receives 400. Invalid request data returns 422.

See `/docs` for each operation's parameters, request body, planned response and errors. The [shared contracts](../gamer_shared/src/gamer_shared/contracts/saves_contracts.py) list every path and result type. Use the generated `SavesClient` with `on_behalf_of` set to the user ID. From the repository root, regenerate with `uv run python services/backend/scripts/generate_clients.py`.

For example, send `POST /api/saves` with `Authorization: Bearer <service-token>`, `X-User-Id: user-1` and this JSON:

```json
{"name":"First run","kind":"save","target":{"scope":"game","game_id":"game-1"}}
```

Use `GET /api/captures?slot_id=slot-1` with the same headers to list captures. List operations accept `limit` (1–200, default 50) and `offset` (default 0).

`app/services` reserves space for slot management, versions, checkouts, captures and the Sigil and Ludusavi adapters. None of these integrations run yet.

Run `uv sync --all-packages` from the repository root. From `services/backend/saves_api`, run `uv run hypercorn app.main:app` to start the service or `uv run pytest` to run the tests.

`healthz()` in `app/main.py` takes no parameters. `GET /healthz` returns HTTP 200 with `{"status":"ok"}`. The check requires no authentication and does not test database or storage connectivity. It is excluded from OpenAPI so it will not become a generated client method.
