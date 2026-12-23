# Distributed rate limiting

`runtime.rate_limiter` is the factory for opt-in route quotas, mirroring
`runtime.auth`. Constructing a runtime does not limit any route.

```python
from fastapi import Depends
from gamer_shared.dependencies.rate_limit import RateLimitPolicy

SEARCH = RateLimitPolicy(name="search", max_requests=30, window_seconds=60)

@router.get("/search", dependencies=[Depends(runtime.rate_limiter.enforce(SEARCH))])
async def search(...):
    ...
```

## Who is counted

`enforce(policy)` is keyed on `runtime.auth.get_principal`, so the token is
verified once per request however many guards a route stacks. Users, and
services acting for a user via `X-User-Id`, share that user's bucket; a service
acting for itself is counted as the service.

- `principal_dependency=runtime.auth.require_permission(...)` keys on a narrower
  guard. Its 401/403 wins and spends no quota.
- `identify=` keys on the request instead (a provider account, a resource, or
  `request_identifier` for an unauthenticated per-peer limit). No principal is
  resolved. Raw `X-User-Id` / `X-Forwarded-For` headers are never trusted, so
  configure proxy handling at the server. Public per-IP protection belongs at
  the edge.

## Behavior

Counting is a sliding window in Upstash (`UPSTASH_REDIS_REST_URL` /
`UPSTASH_REDIS_REST_TOKEN`). It uses its own client, not `CacheMaster`, so a
cache fallback never turns quotas into per-instance counters. `policy.cost`
lets one request spend more than one unit.

Allowed requests get `RateLimit-Limit`, `RateLimit-Remaining` and
`RateLimit-Reset` (seconds) headers. Rejected requests get a 429 with
`Retry-After` (at least one second). Routes that return their own `Response`
must copy `decision.headers()` onto it themselves.

When Upstash is unconfigured or the check fails, the request is admitted
uncounted, with no quota headers, and the dependency returns `None`.

Keys are `{CACHE_NAMESPACE}:{ENV}:{SERVICE_NAME}:ratelimit:{policy.name}:...`.
Replicas of one service share counters. Policy names must be unique within a
service, and every replica must agree on a policy's quota.

An idempotent replay still passes route dependencies and spends quota.
