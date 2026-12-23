# Saves API

`app/api/saves_route.py` declares 12 operations for the save slots of a game, the lease a client holds on a slot, and save versions. `app/api/captures_route.py` declares six operations for screenshots and videos. A capture belongs to a save slot, and it is kept whether or not its session added a save version. The database models are in `app/models/database_models.py`.

Both routers are stubs. Authorized, valid calls return HTTP 501 with `{"detail":"Not implemented"}`. No request reads or writes save storage.

`app/core/runtime.py` creates the shared `ServiceRuntime` with `SERVICE_NAME` defaulting to `saves-api`. Before importing the service, configure `ZITADEL_ISSUER`, `ZITADEL_PROJECT_ID`, `ZITADEL_CLIENT_ID` and `ZITADEL_CLIENT_SECRET`. Set `ZITADEL_SERVICE_IDENTITIES` to a JSON object mapping trusted service subject IDs to service names. `lifespan()` in `app/main.py` warms the token verifier on startup and closes runtime resources on shutdown.

Every operation under `/api` requires a service bearer token and `X-User-Id`. The dependencies in `app/api/__init__.py` require `SAVES_READ` for GET and `SAVES_WRITE` for mutations. Missing or untrusted credentials return 401. Insufficient permissions return 403. A permitted service that omits the acting user or supplies a blank header receives 400. Invalid request data returns 422.

See `/docs` for each operation's parameters, request body, planned response and errors. The [shared contracts](../gamer_shared/src/gamer_shared/contracts/saves_contracts.py) list every path and result type. Use the generated `SavesClient` with `on_behalf_of` set to the user ID. From the repository root, regenerate with `uv run python services/backend/scripts/generate_clients.py`.

## Saves Route

Every save slot belongs to one game. A save travels as a Sigil binary, which is the body of the request or of the response with the media type `application/octet-stream`. A route that takes a Sigil binary takes its other values as query parameters. A route that answers with one names the version in the `X-Save-Version-Id` response header.

| Operation | Method and path under `/api/saves` | What it does |
|---|---|---|
| `create_save_slot` | `POST /slots` | Creates a slot from `source_version_id`, from the Sigil binary in the body, or empty. |
| `list_save_slots` | `GET /slots?game_id=` | Lists the slots of one game. |
| `get_save_slot` | `GET /slots/{save_slot_id}` | Returns one slot with its current version. |
| `update_save_slot` | `PATCH /slots/{save_slot_id}` | Makes another version current, ends branches, or changes the name, favourite mark or tags. |
| `delete_save_slot` | `DELETE /slots/{save_slot_id}` | Deletes the slot and every version of the slot, pinned or not. |
| `check_out_save_slot` | `POST /slots/{save_slot_id}/checkout` | Creates a lease on the slot and answers with the current version's Sigil binary, or 204 when the slot has no file yet. The `X-Save-Lease-Id` response header names the lease. |
| `add_save_version` | `POST /slots/{save_slot_id}/versions` | Adds the Sigil binary in the body as a version, under `lease_id`. The answer says whether the version became current or a branch. |
| `release_save_slot` | `DELETE /slots/{save_slot_id}/checkout/{lease_id}` | Ends the lease. |
| `list_save_versions` | `GET /versions?save_slot_id=` or `?game_id=` | Lists the versions of one slot, or of every slot of one game. |
| `get_save_version` | `GET /versions/{version_id}` | Returns the details of one version. |
| `toggle_save_version_pin` | `PUT /versions/{version_id}/pin` | Pins or unpins a version. |
| `export_save_version` | `GET /export?version_id=` or `?save_slot_id=` | Downloads one version, or the current version of one slot. |

A client creates a slot once with `create_save_slot`. To play, the client finds the slot with `list_save_slots`, takes it with `check_out_save_slot`, sends each new save with `add_save_version` and gives the slot back with `release_save_slot`. To download one save, the client finds the version with `list_save_slots` and `list_save_versions` and fetches it with `export_save_version`.

On `SavesClient`, `create_save_slot` and `add_save_version` take the Sigil binary as `content`. `check_out_save_slot` and `export_save_version` are async context managers that yield the `httpx.Response` before its body is read, so the caller reads the Sigil binary and the response headers from it.

## Leases

`check_out_save_slot` creates a lease and names it in the `X-Save-Lease-Id` response header. `X-Save-Lease-Expires-At` says when the lease ends, which is `SAVE_LEASE_SECONDS` later (21,600 seconds, six hours, by default). Until the lease ends or the client calls `release_save_slot`, the Saves API refuses with 409 to check the slot out again, to change it or to delete it.

The client sends each new save to `add_save_version` with `lease_id`. The Saves API accepts the lease's ID even after the lease has ended, and compares the version the lease started from with the slot's current version.

- When the two are the same, the new version becomes the slot's current version, and the answer has `became_current: true`.
- When they differ, another client checked the slot out and changed it after the lease ended. The new version becomes a branch: the Saves API adds it to the slot's `branch_version_ids`, and the answer has `became_current: false`.

The client decides what to show the user about a branch. The user makes a branch current with `update_save_slot` and the body `{"current_version_id":"<branch version>"}`, or leaves it. For example, a session checks a slot out at version `v1` and loses its connection for seven hours. Meanwhile a second session checks the slot out and adds `v2`. When the first session sends its save, the save becomes branch `v3` with parent `v1`, and `v2` stays current.

A request with `promote=false` always adds the version as a branch.

A branch is a lineage, not one version. `branch_version_ids` lists the newest version of each branch, and following `parent_version_id` back from that version gives the branch's history. So when the first session in the example sends another save, `v4` with parent `v3`, `v4` replaces `v3` in `branch_version_ids`. A version that was current and is an ancestor of the new current version is not listed, because the lineage of the new current version includes it.

When the user makes a branch current, the line that was current becomes a branch. In the example, making `v4` current puts `v2` into `branch_version_ids`, because `v4` does not descend from `v2`.

A branch stays until the user ends it. `update_save_slot` with the body `{"ended_branch_version_ids":["v2"]}` removes `v2` from `branch_version_ids`. No version is deleted: the versions of the ended branch stay in the history, and pruning then treats them as any other old version. One request can make a branch current and end the line that was current, for example `{"current_version_id":"v4","ended_branch_version_ids":["v2"]}`.

For example, send `POST /api/saves/slots?game_id=game-1&name=First%20run&kind=save` with `Authorization: Bearer <service-token>` and `X-User-Id: user-1`. An empty body creates an empty slot. A Sigil binary as the body, with `Content-Type: application/octet-stream`, becomes the slot's first version.

Use `GET /api/captures?slot_id=slot-1` with the same headers to list captures. List operations accept `limit` (1–200, default 50) and `offset` (default 0).

## Versions and retention

`SaveSlot.current_version_id` always names a version. An empty slot starts with an `initial` version with no file or digest. `SaveVersion` owns the clock, the emulator that wrote the save and the session's play time. The slot owns the total play time and any required emulator. The slot summary embeds `current_version` for callers.

No route deletes a version. To stop using the current version, the user makes another live version current with `update_save_slot`, for example with the body `{"current_version_id":"version-1"}`. The versions made after `version-1` stay in the history, so the history can branch. `parent_version_id` says where each version came from and never changes.

Pruning deletes the stored file of an old version and sets `deleted_at` on the record. The record stays in MongoDB, so the history stays complete after the file is gone. The file metadata on a deleted version describes the file that was deleted. Only `delete_save_slot` removes version records.

`PUT /api/saves/versions/version-1/pin` accepts `{"is_pinned":true}` to keep a version's file from pruning, or `false` to unpin it.

`app/services/versions/retention.py` implements `plan_retention(slot, versions, settings, deleted_at)`. Pass every version record of one slot, including the ones already marked deleted. A parent that is missing from `versions`, or a current version that is missing or deleted, raises `ValueError`. The planner returns updated records and candidate file IDs, not database writes or storage requests. It orders the live versions of the whole slot by `created_at`, across branches. It protects the current version, the versions in `branch_version_ids`, pinned versions and the newest `SAVE_MIN_VERSIONS` live versions (default 3). It selects the oldest remaining versions until at most `SAVE_MAX_VERSIONS` (100) and `SAVE_MAX_STORAGE_BYTES` (1,000,000,000) remain, counting each stored file once. Protected versions can exceed either limit.

The future commit path must persist the deletion marks and verify that no live references remain across slots before requesting object deletion. The Storage API client and save persistence are not connected yet.

Run `uv sync --all-packages` from the repository root. From `services/backend/saves_api`, run `uv run hypercorn app.main:app` to start the service or `uv run pytest` to run the tests.

`healthz()` in `app/main.py` takes no parameters. `GET /healthz` returns HTTP 200 with `{"status":"ok"}`. The check requires no authentication and does not test database or storage connectivity. It is excluded from OpenAPI so it will not become a generated client method.
