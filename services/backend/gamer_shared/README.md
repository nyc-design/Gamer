# Gamer Shared

Code shared by every Gamer backend API: contracts between APIs, generated clients, settings, the cache, auth, the HTTP transports, middleware, MongoDB access and pagination. It is a library, not a service, so it has no LikeC4 element.

## Where it comes from

Everything except `contracts/` was ported on 2026-12-13 from WatchParty-Link's `watchparty_shared` (branch `v2-neil-implementation`, pull request 100, commit `ab467cc`), with its tests. The code is kept close to that package so a fix there can be carried over. The port changed only what names WatchParty:

- The package, the base error (`GamerError`) and the default cache namespace (`gamer`) were renamed.
- `core/services.py` lists Gamer's eight APIs, and `core/settings.py` has one `<API>_API_URL` setting for each.
- `dependencies/auth/permissions.py` holds a provisional permission list and grants. They were derived from the calls between APIs in the LikeC4 model and were not designed. Review them when the first route guard is written.

Not ported, because they describe WatchParty's own APIs: its contracts modules, its generated clients, and `CachedCredentialsClient`, which wraps the generated Credentials client. Gamer's Credentials API has no contracts yet.

No Gamer service uses the ported code yet. Three differences from the Arcade API were decided on 2026-12-13:

- A service's shared infrastructure object keeps the name `runtime` (`ServiceRuntime`). A machine that plays games is called an arcade everywhere in Gamer, so the word runtime has one meaning.
- `MongoCollection` writes a model's `model_dump()` and never reads MongoDB's `_id` back, so a model carries its own ID under a unique index. Gamer follows this: `MongoDocument` in the Arcade API and the Saves API has a plain `id` field.
- `scripts/generate_clients.py` requires every response model of a service to be in that service's contracts module. The Arcade Route's contracts stay in the Arcade API, because the route's only caller is the Arcade Agent, which is written in Rust and cannot use a Python client. Each of those routes passes `openapi_extra=NO_GENERATED_CLIENT` (from `gamer_shared.clients`), and the script gives such a route no client method.

## Contracts

`src/gamer_shared/contracts/saves_contracts.py` defines both Saves and Captures contracts. The generated `SavesClient` takes `on_behalf_of` for the acting user. List request models validate query parameters, which remain keyword arguments on the generated client. A save travels as a Sigil binary in the body of a request or a response. On `SavesClient`, `create_save_slot` and `add_save_version` take the binary as `content`, and `check_out_save_slot` and `export_save_version` yield the unread response. `check_out_save_slot` names a lease in the `X-Save-Lease-Id` response header, and `add_save_version` takes that `lease_id` and answers with `AddedSaveVersion`, which says whether the version became current or a branch. `toggle_save_version_pin` takes `ToggleSaveVersionPinRequest`. Slot summaries embed `current_version`; version summaries retain `parent_version_id` and use `deleted_at` to mark a version whose file pruning deleted. See the [Saves API](../saves_api/README.md) for examples and stub behavior.

`src/gamer_shared/contracts/arcade_contracts.py` holds what the Arcade API's Session Route takes and returns. A route belongs here only when another Gamer API calls it. Each contracts module starts with a list of every method and path and its result.

The sections below are the ported package's own documentation. Their examples name a `storage_api` and a `library_api`, which Gamer also has, but the routes and models in the examples are illustrations and not Gamer's.

## Boundary

`gamer_shared` owns:

- the base settings class and the environment-variable names every service reads
- `ServiceRuntime`: how cache, inbound auth, and the outbound token provider are
  constructed and connected
- ZITADEL endpoint construction (token / JWKS / discovery) and
  the project audience scope
- Authlib client creation, service-token minting, caching, and refresh
- the in-process + Upstash Redis cache tiers, encrypted and single-flight locked
- inbound access-token verification (local JWKS, cached, rotation-aware)
- principals and the code-owned permission matrix
- the FastAPI security dependencies
- the structlog configuration, and the OpenTelemetry packages every service
  runs under

The OIDC *login* (BFF) client is **not** here — it belongs to client-api, the
only service that runs the browser authorization-code flow.

Each service owns only its settings subclass, its environment values, and a
one-line `runtime.py`.

## Service wiring

```python
# storage_api/settings.py
from pydantic import AnyHttpUrl
from gamer_shared.core.settings import SharedSettings


class Settings(SharedSettings):
    library_api_url: AnyHttpUrl


settings = Settings()
```

```python
# storage_api/runtime.py
from storage_api.settings import settings
from gamer_shared.runtime import ServiceRuntime


runtime = ServiceRuntime(settings)
```

That is the whole of a service's shared-infrastructure wiring. `ServiceRuntime`
owns how the pieces are built and connected:

| | |
|---|---|
| `runtime.cache` | two-tier cache: in-process, then Upstash Redis |
| `runtime.verifier` | inbound: verifies bearer tokens against the ZITADEL JWKS |
| `runtime.auth` | inbound: principals and route guards |
| `runtime.token_provider` | outbound: this service's own ZITADEL service token |
| `runtime.internal_transport` | outbound: authenticated calls to other Gamer services |
| `runtime.external_requests` | outbound: third-party APIs; `bearer=` for provider tokens |
| `runtime.rate_limiter` | opt-in distributed route quotas |
| `await runtime.idempotency_check(request)` | cached value and optional publication handle |
| `await runtime.idempotency_store(value, owner)` | best-effort value publication |

Inbound and outbound auth stay separate on purpose — `auth` proves who is
calling us, `token_provider` proves who we are to somebody else — but they share
`runtime.cache`, so a service holds one Redis connection rather than one per
consumer. Components are built on first use, so importing the runtime sets up no
network clients.

Everything else in the service imports that one object:

```python
from storage_api.runtime import runtime
```

Install the shared middleware once on the app:

```python
from gamer_shared.middleware import install_middleware

app = FastAPI(lifespan=lifespan)
install_middleware(app)
```

It adds an `X-Request-Id` to every request (kept from Caddy or the calling
service when well formed), binds it and the caller's `actor` into every log
line, forwards it on `internal_transport` calls, writes one access line per
request (`configure_logging` silences Uvicorn's own access log), and maps errors to `{"detail": ...}`
responses: `AuthenticationError` 401, `AuthorizationError` 403, a failed
upstream call 404 / 503 (rate limited, `Retry-After` kept) / 502 / 504, and
anything unexpected a generic 500. Internals and upstream query strings never
reach the response or the logs.

For a FastAPI lifespan, `await runtime.startup()` warms the JWKS and
`await runtime.aclose()` releases whatever was built.

Every service reads the same variable names (values differ per deployment):

```bash
SERVICE_NAME=storage-api
ZITADEL_ISSUER=https://<instance>.zitadel.cloud
ZITADEL_CLIENT_ID=...
ZITADEL_CLIENT_SECRET=...
ZITADEL_PROJECT_ID=...
ZITADEL_SERVICE_IDENTITIES='{"<client-api-sub>":"client-api"}'

UPSTASH_REDIS_REST_URL=...
UPSTASH_REDIS_REST_TOKEN=...
UPSTASH_REST_RETRIES=1                      # optional
UPSTASH_REST_RETRY_INTERVAL_SECONDS=0.1     # optional, SDK default is 3s
CACHE_NAMESPACE=gamer          # optional, defaults to "gamer"
CACHE_ENCRYPTION_KEY=...    # comma-separated Fernet keys, same value everywhere
```

Generate the encryption key once and store it in GCP Secret Manager:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

### Calling another service

```python
from storage_api.runtime import runtime
from gamer_shared.core.services import Service

response = await runtime.internal_transport.get(
    Service.LIBRARY_API,
    f"/internal/items/{item_id}",
    on_behalf_of=principal.user_id,  # omit for work the service does for itself
)
item = response.json()

await runtime.internal_transport.post(
    Service.LIBRARY_API, "/jobs", json=job, idempotency_key=key
)

async with runtime.internal_transport.stream(
    Service.LIBRARY_API, "GET", f"/jobs/{job_id}/events"
) as events:
    async for line in events.aiter_lines():
        ...
```

`get` / `post` / `put` / `patch` / `delete` (and `request`) take the target
`Service` and a path; `stream` also takes the method and yields the response
before its body is read (SSE, large payloads). The base URL comes from
`<SERVICE>_API_URL`, and any other keyword argument (`json=`, `params=`,
`timeout=`, ...) goes to httpx.

The transport alone sets the identity headers, and rejects them in `headers=`:
the service token as `Authorization`, `on_behalf_of` as `X-User-Id` (the callee
sees it as `principal.on_behalf_of`), and `idempotency_key` as
`Idempotency-Key`. Whether that is the parent request's key or a derived child
key is the caller's call. `principal.user_id` is the acting user for either
principal kind, so a service forwards whoever it is serving.

A 401 is retried exactly once after `token_provider.invalidate()` drops the
rejected token, so a revoked or rotated token recovers on a fresh mint. Nothing
else is retried, so a mutation never runs twice on a timeout or 5xx; any other
non-2xx raises `httpx.HTTPStatusError` with the body read. Calls default to
`INTERNAL_HTTP_TIMEOUT_SECONDS` (30s).

Under the hood the transport calls `runtime.token_provider.authorize()` and
sends through the provider's own client. `authorize()` requests only ZITADEL
protocol scopes: `openid` and the Gamer
project-audience scope. It walks the cache tiers — in-process, then Upstash
Redis, then the single-flight lock — and only calls ZITADEL when none of them
yields a usable token. A token is considered usable until it is within
`SERVICE_TOKEN_REFRESH_MARGIN_SECONDS` (default 5 min) of expiry. Authlib
attaches the token to the request.

Gamer permissions such as `storage:resolve` are not OAuth scopes and are
never sent to ZITADEL. The immutable token `sub` is mapped to a logical service
through `ZITADEL_SERVICE_IDENTITIES`, while the service-to-permission grant
matrix lives in `auth/permissions.py`.

### Calling a third-party API

```python
from gamer_shared.http.external_requests import Retry

response = await runtime.external_requests.get(
    f"{RD_API}/torrents",
    bearer=rd_token,
    retry=Retry(),  # optional
    cache_ttl=30,  # optional, seconds
)
```

`bearer=` sets `Authorization: Bearer ...`; other auth goes through httpx's
`headers=` / `params=` / `auth=`. A non-2xx raises `httpx.HTTPStatusError`.
Both options are off by default:

- `retry=Retry()` retries 429 / 500 / 502 / 503 / 504 and connection errors,
  3 attempts, exponential backoff with full jitter from 0.5s, capped at 30s. A
  provider's `Retry-After` wins. `Retry(backoff="constant", attempts=5,
  statuses=frozenset({429}), ...)` tunes it. The request is resent as is, so
  only opt a mutation in when repeating it is safe. `stream()` retries only
  before yielding.
- `cache_ttl=` keeps a successful response in `runtime.cache` (encrypted in
  Redis). The key digests method, URL, query, headers, bearer and body, so one
  user's response is never served to another.

### Protecting an endpoint

```python
from fastapi import APIRouter, Depends

from storage_api.runtime import runtime
from gamer_shared.dependencies.auth import Permission

router = APIRouter()


@router.get(
    "/internal/files/{file_id}",
    dependencies=[Depends(runtime.auth.require_permission(Permission.STORAGE_READ))],
)
async def get_file(file_id: str): ...
```

Take the principal as an argument when the handler needs it:

```python
async def get_file(
    file_id: str,
    principal=Depends(runtime.auth.require_permission(Permission.STORAGE_READ)),
): ...
```

`runtime.auth.get_principal` is the one dependency that identifies the caller:
it takes the bearer token (declared through `HTTPBearer`, so it shows in
OpenAPI), verifies it with `runtime.verifier`, and decides what the caller is. A
missing, malformed, non-Bearer or invalid token is a `401`. Only our own services get in: a token is one of our services
when its immutable `sub` is listed in `ZITADEL_SERVICE_IDENTITIES`, and anything
else is rejected, an end user's token included. A user's ZITADEL subject is not
their Gamer user id, so only client-api accepts user logins, with a guard
of its own, and every other service learns the user from the `X-User-Id` a
service sends. Every guard declares `get_principal` with `Depends`, so FastAPI's
per-request dependency cache verifies the token once however many guards a route
stacks — rate limiting will hang off the same dependency.

| Guard | Passes |
|---|---|
| `runtime.auth.require_permission(*permissions)` | a service holding every listed permission |
| `runtime.auth.require_user_id(*permissions)` | the same, and hands the route the user the call is for, read only from the service's `X-User-Id`; a missing or empty header → `400` |
| `runtime.auth.require_service()` | any Gamer service, no permission of its own |

Missing token, invalid token, or an identity that is not a known service
(an end user's token included) → `401`. A service that lacks a required
permission → `403`. A service may pass
`X-User-Id` to act for a user; it lands on `principal.on_behalf_of`.

### Idempotency

Routes explicitly call two **async** helpers. There is no decorator, custom
route class, signature rewriting, or response interception:

```python
from fastapi import APIRouter, Depends, Request

from storage_api.runtime import runtime

router = APIRouter()


@router.post("/items", dependencies=[Depends(runtime.auth.get_principal)])
async def create_item(request: Request, payload: dict):
    value, owner = await runtime.idempotency_check(request)
    if value is not None:
        return value

    value = await create_item_in_library(payload)
    published = await runtime.idempotency_store(value, owner)
    return value
```

Both helpers await `runtime.cache`: memory first, Upstash Redis second. The
returned `owner` is an opaque handle carrying the cache key, request fingerprint,
and lock token; pass it unchanged to `idempotency_store`. No header means
`(None, None)` and storing with no owner returns `False`.

A matching request returns its cached JSON-compatible value. The route owns its
response model, status and headers; these helpers do not cache `Response` objects,
streams, or HTTP metadata. Pydantic values are encoded to JSON-compatible data,
so a hit may return a dict rather than the original model instance. `None` is the
miss sentinel and is not cached. Call store only for results you want replayed.

The check runs inside the route after its dependencies. Keyed calls require a
trusted principal, and keys are scoped by environment, service, caller/delegated
user, method and path. Reusing a key with different query/body/content type or
while a live lock is held returns `409`. A missing/failed cache never blocks
route execution; store returns whether publication succeeded. Cached results
expire after `IDEMPOTENCY_TTL_SECONDS` (default 24h).

If the route raises or returns before calling store, its lock expires after
`CACHE_LOCK_TTL_SECONDS` (default 10s). There is no heartbeat or automatic cleanup
wrapper. Locks reduce duplicate work, not guarantee its absence. Durable
side-effect deduplication belongs to workflow IDs / downstream unique operation
IDs. Existing response-envelope cache entries use a different shape; this helper
uses its own key namespace rather than replaying them as route values.

### Pagination

Every list endpoint takes `?limit=` (default 50, at most 200) and `?offset=`,
and answers with the same envelope. Filters and sort stay ordinary query params
of the route:

```python
from gamer_shared.pagination import Page, PageQuery


@router.get("/torrents")
async def list_torrents(page: PageQuery, status: str | None = None) -> Page[Torrent]:
    return await runtime.torrents.page(query, page, sort=[("created_at", 1)])
```

The response is `{"items": [...], "total": 120, "limit": 50, "offset": 0}`,
where `total` counts every match rather than the page.

### MongoDB

Each service has one database, from `MONGODB_URI` and `MONGODB_DATABASE` (or
the database named in the URI). `runtime.database` connects on first use, with
PyMongo's native async client. A service names its collections once on its
runtime, each with the Pydantic model its documents are:

```python
class StorageRuntime(ServiceRuntime):
    @cached_property
    def files(self) -> MongoCollection[StorageFile]:
        return self.database.collection("files", StorageFile)

    async def startup(self) -> None:
        await super().startup()

        await self.files.create_index("file_id", unique=True)
```

Routes then read and write models, with plain MongoDB filters and updates:

```python
file = await runtime.files.find_one({"user_id": user_id, "file_id": file_id})
files = await runtime.files.find({"user_id": user_id}, sort=[("created_at", 1)])
found = await runtime.files.page(
    {"user_id": user_id}, page, sort=[("created_at", 1)]
)  # Page[StorageFile]

await runtime.files.insert(file, another)
await runtime.files.replace({"file_id": file.file_id}, file, upsert=True)
written = await runtime.files.replace_many(
    files, key="file_id", upsert=True
)  # one batch
await runtime.files.update({"user_id": user_id}, {"$set": {"size": 0}})
await runtime.files.delete({"user_id": user_id})
await runtime.files.count({"user_id": user_id})
```

`replace_many` sends one unordered batch and returns the models MongoDB wrote:
a document it rejects is logged and left out rather than failing the rest, so a
route that answers per item builds its answer from the return value.

A document is the model's `model_dump()`; Mongo's `_id` is not read back, so a
model carries its own id under a unique index. Anything the class does not
cover is still there as `runtime.files.collection`, the PyMongo collection.

Tests run against a real server. `pytest_plugins = ["gamer_shared.database.testing"]`
in a `conftest.py` gives every test a `mongodb` fixture: `(uri, name)` of an
empty database that is dropped afterwards. It uses `MONGODB_TEST_URI` (CI sets
it), else localhost, and skips when nothing answers there:

```bash
docker run --rm -d -p 127.0.0.1:27017:27017 mongo:8
```

### Contracts and clients

Service-to-service calls have two halves, one module per service each, named for the service that owns the endpoints:

- `gamer_shared.contracts.arcade_contracts` holds the request and response models. The Arcade API types its routes with them. No network code, no database models.
- `gamer_shared.clients.arcade_client` holds `ArcadeClient`, which makes the calls through `InternalTransport` and returns those models. It was generated from the Session Route while that route is still a stub, so it changes whenever the route does.

A service builds only the clients it uses, on its own runtime:

```python
# client_api/app/core/runtime.py
class ClientRuntime(ServiceRuntime):
    @cached_property
    def arcade_client(self) -> ArcadeClient:
        return ArcadeClient(self.internal_transport)


runtime = ClientRuntime(settings)

# anywhere in client-api
session = await runtime.arcade_client.get_session(session_id, on_behalf_of=user_id)
```

Clients are generated, never edited. A service declares a route with models from its contracts module; the client gets one method per route, named after the route function and taking its parameters. A route that paginates also gets `<name>_all_pages`, built on `InternalTransport.get_all_pages`. A route can carry raw bytes instead of JSON, declared in its OpenAPI operation as a `{"type": "string", "format": "binary"}` schema. For a request body of raw bytes, the method takes `content`, either whole as `bytes` or in chunks as an async iterable. For a response of raw bytes, the method is an async context manager that yields the `httpx.Response` before its body is read, so the caller can read a large file in chunks with `aiter_bytes()` and read the headers from the same response. After adding or changing a route, from the repo root:

```bash
uv run python services/backend/scripts/generate_clients.py
```

The same script with `--check` fails when a client no longer matches its service. The contracts stay hand-written: a route answering with a model that is not in its contracts module fails generation. The exception is a route that no Gamer service calls: it passes `openapi_extra=NO_GENERATED_CLIENT`, gets no method, and keeps its models in its own API. The generated files are excluded from `ruff format`, because the script compares each file with what it would write.

Until the Library API and the Saves API have routes and contracts, the Arcade API calls them through hand-written stubs in `arcade_api/app/services/clients/`. Those stubs are deleted when the generated clients exist.

## Caching

Cloud Run scales to many short-lived instances, so anything expensive to obtain
is cached in two tiers:

```
in-process (MemoryCache)  ──►  Upstash Redis (RedisCache)  ──►  origin (ZITADEL)
```

`CacheMaster` is the object services hold. Every method on it does the combined
thing — reads memory before Redis, writes memory *and* Redis — and the two tiers
stay addressable underneath for the rare caller that means one of them
specifically:

```python
await cache.get("k")  # memory, then redis
await cache.memory.get("k")  # this instance only
await cache.redis.get("k")  # the shared tier only
```

`get` / `set` / `delete` / `acquire_lock` / `release_lock` / `renew_lock` /
`get_or_acquire_lock` / `set_and_release_lock` / `aclose` are named the same on
all three, so moving a call between them changes its reach, never its meaning.
`clear()` is memory-only: Redis is shared by every service and there is no
flush that would be safe to expose.

Every read returns the value **and how long the tier will keep it** —
`(value, ttl)`, or `(value, ttl, owner)` from the lock-bidding variants. No read
takes a TTL: `CacheMaster` backfills memory with whatever Redis reports it has
left, so a local copy expires exactly when the shared one does and cannot serve
an entry the shared tier has already dropped. `ttl_seconds` always means the
artifact's own lifetime; the lock's is always `lock_ttl_seconds`.

- **Service tokens** — keyed by `client_id` + fixed protocol scope set, TTL trimmed to expire
  one refresh margin before the token does. A cold instance reuses a token
  minted by a warm one instead of hitting ZITADEL.
- **JWKS** — keyed by issuer, TTL `JWKS_CACHE_SECONDS`. Redis holds the raw
  document; the memory tier is backfilled from it on the way past.

Keys are `<CACHE_NAMESPACE>:<ENV>:<domain>:<discriminator>` and are built by
whoever owns the artifact — `TokenProvider._cache_key`, `JWKSCache` — so
environments never share cached credentials.

The cache is best-effort: Redis errors are logged and treated as a miss, so an
Upstash outage degrades to direct ZITADEL calls rather than failing requests.
With Upstash unconfigured, everything still works with the in-process tier only.

The Upstash client's own retry is configured down from its 3-second default
(`UPSTASH_REST_RETRY_INTERVAL_SECONDS`) — a stalled request costs more here
than a cache miss does, and the default would consume most of the window a
waiting instance is given. `read_your_writes` stays on, so an instance that has
just written a token is guaranteed to read it back.

### Single flight

A scale-out burst can miss the same cold key on every instance at once. Rather
than letting fifty instances mint the same token, the first one to reach the
origin takes a lock (`<key>:lock`) and the rest poll the key for
`CACHE_LOCK_WAIT_SECONDS` (default 5 s) waiting for its write:

```
memory miss ──► redis miss ──► lock won?  ── yes ─► fetch, write through, unlock
                                 └───────── no ──► poll redis, then 401
```

`acquire_lock` takes the lock at both tiers, memory first: concurrent handlers
inside one instance settle locally, so an instance spends a single Redis lock
bid no matter how many of its handlers missed the key. Losing the Redis bid
hands the local lock straight back, so a loser never blocks its own instance.

Each poll combines the read and the lock bid in **one atomic Lua operation**,
so a stampede costs one HTTP request per instance per tick rather than two. A cache hit returns the value without acquiring a lock; only a miss bids for
ownership. A tiered Redis hit releases only the temporary local lock acquired
on the preceding memory miss. Existing unrelated locks are left untouched.

A holder that wins the lock finishes with `set_and_release_lock`, which
checks ownership, publishes and unlocks in a single Lua operation — one round trip rather
than two, and no window in which the lock is free but the value is not yet
there for the waiters to find.

`set_and_release_lock`, `release_lock`, and `renew_lock` return whether the
operation was applied: `True` for success, `False` for lost ownership. The Redis
tier returns `None` when unavailable or publication is deliberately skipped;
`CacheMaster` then returns the memory result. A confirmed Redis ownership loss
is not converted into local publication. Renewal extends only a live owned lock;
it is available at all three tiers but is not required by route replay.

Each poll retries the lock as well as reading the key, so a holder that dies
mid-fetch only stalls the others until its `CACHE_LOCK_TTL_SECONDS` (default
10 s) lapses — whoever claims it next mints on everyone's behalf.

A wait that runs out with the lock still held raises rather than falling
through to the origin — the token endpoint is evidently already struggling, and
piling on is exactly what the lock exists to prevent. With Redis unavailable
there is nothing to coordinate through, so every caller is told it owns the
lock and proceeds.

### Encryption

Anything holding a live credential is encrypted before it reaches Redis, so the
Upstash REST token alone is not enough to read a service token. The primitive
is `cryptography.fernet.MultiFernet` — no bespoke envelope format, no bespoke
key handling.

`CACHE_ENCRYPTION_KEY` is a comma-separated list of Fernet keys shared by every
service through GCP Secret Manager. The **first** encrypts, **any** of them
decrypts, so a rotation is: prepend the new key, redeploy, drop the old one
once the TTLs have turned over. Nothing is re-encrypted in place.

Fernet tokens carry their own version byte, timestamp and HMAC, so a tampered
value, a value encrypted under a dropped key, and a plaintext value planted in
an encrypted slot all fail identically. Every one is treated as a cache miss,
which makes rotation a self-healing refetch rather than an outage.

Fernet has no additional-authenticated-data channel, so an envelope copied to
another cache key still decrypts. Reuse is prevented one level up instead:
`TokenProvider` checks the token's own `scope` claim covers what was asked for,
which also catches ZITADEL granting fewer scopes than requested.

Without a configured key, sensitive values are **not written to Redis at all**
rather than written in plaintext; the deployment silently degrades to
in-process-only credential caching. JWKS is public and is cached unencrypted.

## Token verification

Verification is local JWKS validation, and only that. The key set is fetched at
boot (`TokenVerifier.warm_up()`) and read through the shared cache on the same
single-flight path service tokens use, so a scale-out that cold-starts fifty
instances costs ZITADEL one fetch rather than fifty. ZITADEL is never called on
the hot path.

A token presenting an unknown `kid` is the only signal we get that ZITADEL has
rotated its keys, so that case drops the cached document and refetches — rate
limited by `JWKS_MIN_REFRESH_SECONDS`, so a stream of forged `kid`s cannot turn
into a stream of JWKS requests.

Issuer and audience (project ID / client ID) are both enforced, with
`TOKEN_LEEWAY_SECONDS` (60 s) of clock skew allowed.

## Logging

`structlog` does the logging; this package only configures it.
`configure_logging(settings)` is called once at startup and installs a single
named handler on the root logger:

```python
from gamer_shared.core.logging import configure_logging, get_logger

configure_logging(settings)

logger = get_logger(__name__)
logger.warning("Redis get failed", key=key, error=str(exc))
```

Metadata is keyword arguments, never a dict. `get_logger` is safe at import
time — the logger binds lazily, so a module-level logger still picks up the
configuration applied later. Only the handler it installed is replaced on a
second call, so the OTLP log handler that `opentelemetry-instrument` adds at
process start survives and ordering does not matter.

- **Locally** (`ENV=local`) a colourised console renderer; **everywhere else**
  JSON keyed the way Cloud Logging reads a structured line (`severity`,
  `message`), so a deployed line is searchable rather than a `textPayload` blob.
- **Uvicorn, httpx, Authlib and PyJWT** emit ordinary stdlib records. Their
  handlers are cleared and the records run the same processor chain, so one log
  stream is one shape. (This is why structlog rather than Loguru — Loguru
  replaces stdlib logging internally, which means bridging every one of those
  libraries back out of it.)
- **Tracebacks are rendered without frame locals.** Frames in this package hold
  decrypted provider tokens and bearer tokens, and a traceback is the last
  place those should reach a log sink.
- **Trace ids** are stamped onto every record when OpenTelemetry is installed
  and a span is active, so a log line joins the trace it came from.

## Telemetry

There is no telemetry module. OpenTelemetry is applied by its own launcher,
configured entirely by the standard `OTEL_*` environment variables:

```dockerfile
CMD ["opentelemetry-instrument", "uvicorn", "storage_api.main:app", "--host", "0.0.0.0", "--port", "8080"]
```

```bash
OTEL_SERVICE_NAME=storage-api
OTEL_RESOURCE_ATTRIBUTES=deployment.environment=prod
OTEL_EXPORTER_OTLP_ENDPOINT=https://...
OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
OTEL_LOGS_EXPORTER=none          # Cloud Run already scrapes the stdout JSON
```

`opentelemetry-instrument` discovers every installed instrumentor through
entry points and patches the library before the app module is imported, so
FastAPI and httpx are traced without an `instrument_app` call anywhere. Adding
coverage for a new library is adding its `opentelemetry-instrumentation-*`
package to the `telemetry` extra — no code.

These names are deliberately **not** mirrored into `SharedSettings`: the SDK
reads them itself, and a second copy in settings would be the one that is
wrong. Unset `OTEL_EXPORTER_OTLP_ENDPOINT` is a no-op, so local runs need
nothing.

Logs are exported over OTLP as well if `OTEL_LOGS_EXPORTER` says so — the
structured event dict arrives as the log body, not as a stringified one — but
stdout stays the primary sink because Cloud Run ingests it for free.

## Development

Run from this directory, after `uv sync --all-packages` at the repository root:

```bash
uv run pytest
cd .. && uvx ruff check . && uvx ruff format --check .
```

pytest is configured in this package's `pyproject.toml`. The `tests` tree is a package, and shared fakes and constants live in `tests/helpers.py`. `conftest.py` holds fixtures only and is never imported.

The MongoDB tests need a server and are skipped without one (see MongoDB above). The Lua script tests in `tests/unit/cache/test_redis_scripts.py` need `redis-server` and `redis-cli` on the PATH and are skipped without them.

### Test layout

```
tests/
  helpers.py            fakes + constants, imported by test modules
  conftest.py           fixtures only
  rate_limit_helpers.py fakes for the rate limiter
  unit/                 mirrors src/gamer_shared; third parties mocked (FakeRedis, MockTransport)
    auth/ cache/ core/ dependencies/ http/
    database/           against a real MongoDB (see MongoDB above)
    test_runtime.py
```

## Rate limiting

`runtime.rate_limiter` provides opt-in distributed per-principal quotas over
Upstash, independent of caching and idempotency. See [rate-limiting.md](docs/rate-limiting.md)
for route wiring, quota policies, trusted identities, outage behavior, and lifecycle.
