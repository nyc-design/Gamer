# Saves API

`app/api/saves_route.py` declares 17 operations for slots, version history, file transfers and session checkouts. `app/api/captures_route.py` declares six operations for screenshots and videos. Captures belong to a playthrough but do not require save finalization. The database models are in `app/models/database_models.py`.

Both routers are stubs. Authorized, valid calls return HTTP 501 with `{"detail":"Not implemented"}`. No request reads or writes save storage.

`app/core/runtime.py` creates the shared `ServiceRuntime` with `SERVICE_NAME` defaulting to `saves-api`. Before importing the service, configure `ZITADEL_ISSUER`, `ZITADEL_PROJECT_ID`, `ZITADEL_CLIENT_ID` and `ZITADEL_CLIENT_SECRET`. Set `ZITADEL_SERVICE_IDENTITIES` to a JSON object mapping trusted service subject IDs to service names. `lifespan()` in `app/main.py` warms the token verifier on startup and closes runtime resources on shutdown.

Every operation under `/api` requires a service bearer token and `X-User-Id`. The dependencies in `app/api/__init__.py` require `SAVES_READ` for GET and `SAVES_WRITE` for mutations. Missing or untrusted credentials return 401. Insufficient permissions return 403. A permitted service that omits the acting user or supplies a blank header receives 400. Invalid request data returns 422.

See `/docs` for each operation's parameters, request body, planned response and errors. The [shared contracts](../gamer_shared/src/gamer_shared/contracts/saves_contracts.py) list every path and result type. Use the generated `SavesClient` with `on_behalf_of` set to the user ID. From the repository root, regenerate with `uv run python services/backend/scripts/generate_clients.py`.

For example, send `POST /api/saves` with `Authorization: Bearer <service-token>`, `X-User-Id: user-1` and this JSON:

```json
{"name":"First run","kind":"save","target":{"scope":"game","game_id":"game-1"}}
```

Use `GET /api/captures?slot_id=slot-1` with the same headers to list captures. List operations accept `limit` (1–200, default 50) and `offset` (default 0).

## Checkpoints and retention

`SaveSlot.current_version_id` always identifies a checkpoint. An empty playthrough starts with an `initial` checkpoint with no file or digest. A checkout still supplies its version ID. `SaveVersion` owns the clock, writer and session duration. The slot owns lifetime playtime and any required emulator. The slot summary embeds `current_version` for callers.

A `clock_change` can reference the previous file. A restore copies the selected checkpoint’s file and clock but uses the previous current version as its parent. `parent_version_id` never changes, even when that parent is pruned. `deleted_at` marks an unavailable checkpoint without removing its MongoDB document. The recorded file metadata describes the original checkpoint, not permission to read a deleted file.

`PATCH /api/saves/slot-1/versions/version-1` accepts `{"is_pinned":true}` to protect a version or `false` to unpin it. This route is a stub like the other save operations.

`app/services/versions/retention.py` implements `plan_retention(slot, versions, settings, deleted_at)`. Pass the complete history for one slot, including deleted parents. A broken chain raises `ValueError`. The planner returns updated records and candidate file IDs, not database writes or storage requests. It protects the current version, pinned versions and the newest `SAVE_MIN_VERSIONS` live versions (default 3). It selects the oldest remaining versions until at most `SAVE_MAX_VERSIONS` (100) and `SAVE_MAX_STORAGE_BYTES` (1,000,000,000) remain, counting each stored file once. Protected versions can exceed either limit.

The future commit path must persist the deletion marks and verify that no live references remain across slots before requesting object deletion. The Storage API client and save persistence are not connected yet.

Run `uv sync --all-packages` from the repository root. From `services/backend/saves_api`, run `uv run hypercorn app.main:app` to start the service or `uv run pytest` to run the tests.

`healthz()` in `app/main.py` takes no parameters. `GET /healthz` returns HTTP 200 with `{"status":"ok"}`. The check requires no authentication and does not test database or storage connectivity. It is excluded from OpenAPI so it will not become a generated client method.
