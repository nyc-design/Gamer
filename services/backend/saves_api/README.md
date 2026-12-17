# Saves API

`app/api/saves_route.py` declares 16 operations for slots, version history, file transfers and session checkouts. `app/api/captures_route.py` declares six operations for screenshots and videos. Captures belong to a playthrough but do not require save finalization. The database models are in `app/models/database_models.py`.

Both routers are stubs. Valid calls return HTTP 501 with `{"detail":"Not implemented"}`. Missing `X-User-Id` or invalid request data returns HTTP 422. The header identifies the acting user but does not authenticate the caller. No request reads or writes storage.

See `/docs` for each operation's parameters, request body, planned response and errors. The [shared contracts](../gamer_shared/src/gamer_shared/contracts/saves_contracts.py) list every path and result type. Use the generated `SavesClient` with `on_behalf_of` set to the user ID. From the repository root, regenerate with `uv run python services/backend/scripts/generate_clients.py`.

For example, send `POST /api/saves` with `X-User-Id: user-1` and this JSON:

```json
{"name":"First run","kind":"save","target":{"scope":"game","game_id":"game-1"}}
```

Use `GET /api/captures?slot_id=slot-1` with the same header to list captures. List operations accept `limit` (1–100, default 50) and `offset` (default 0).

`app/core` and `app/services` reserve space for runtime configuration, slot management, versions, checkouts, captures and the Sigil and Ludusavi adapters. None of these integrations run yet.

Run `uv sync --all-packages` from the repository root. From `services/backend/saves_api`, run `uv run hypercorn app.main:app` to start the service or `uv run pytest` to run the tests.

`healthz()` in `app/main.py` takes no parameters. `GET /healthz` returns HTTP 200 with `{"status":"ok"}`. The check needs no configuration and does not test database or storage connectivity. It is excluded from OpenAPI so it will not become a generated client method.
