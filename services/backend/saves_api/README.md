# Saves API

Save slots, versions, checkout locks and Sigil finalization. LikeC4: `Backend.SavesAPI`. Database models: `app/models/database_models.py`.

The service currently exposes only a health check. Save operations, storage and checkout processing are not implemented.

Run `uv sync --all-packages` from the repository root. From `services/backend/saves_api`, run `uv run hypercorn app.main:app` to start the service or `uv run pytest` to run the tests.

`healthz()` in `app/main.py` takes no parameters. `GET /healthz` returns HTTP 200 with `{"status":"ok"}`. The check needs no configuration and does not test database or storage connectivity. It is excluded from OpenAPI so it will not become a generated client method.
