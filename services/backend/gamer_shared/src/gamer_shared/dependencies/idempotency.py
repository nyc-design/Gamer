"""Explicit, best-effort replay of JSON-compatible values after authentication.

Call check inside the route after its authentication dependencies, return a hit,
otherwise perform the work and call store. None is the miss sentinel and cannot
be cached. Responses and streams are not supported; models are JSON-encoded.
There is no heartbeat or release API: exceptions before store leave the lock
until its TTL expires. Expired ownership or cache failures never fail route work.
This is replay convenience, not an exactly-once execution guarantee.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any

from fastapi import HTTPException, Request, Response
from fastapi.encoders import jsonable_encoder

from gamer_shared.cache.cache_master import CacheMaster
from gamer_shared.core.logging import get_logger
from gamer_shared.core.settings import SharedSettings

logger = get_logger(__name__)
IDEMPOTENCY_KEY_HEADER = "Idempotency-Key"


@dataclass(frozen=True)
class IdempotencyOwner:
    key: str
    fingerprint: str
    lock_token: str


async def check(
    cache: CacheMaster,
    settings: SharedSettings,
    request: Request,
) -> tuple[Any | None, IdempotencyOwner | None]:
    """Return a cached value or ownership; keyed calls need a trusted principal."""

    client_key = request.headers.get(IDEMPOTENCY_KEY_HEADER)

    if client_key is None:
        return None, None

    principal = getattr(request.state, "principal", None)
    subject = getattr(principal, "subject", None)

    if not subject:
        raise HTTPException(401, "Authenticated principal required for Idempotency-Key")

    if not client_key.strip() or len(client_key) > 256:
        raise HTTPException(400, "Invalid Idempotency-Key")

    key_parts = [
        subject,
        getattr(principal, "on_behalf_of", None),
        request.method,
        request.url.path,
        client_key,
    ]
    digest = hashlib.sha256(
        json.dumps(key_parts, separators=(",", ":")).encode()
    ).hexdigest()
    key = f"{settings.environment}:idempotency-value:{settings.service_name}:{digest}"

    fingerprint = hashlib.sha256(
        json.dumps(
            [
                request.scope.get("query_string", b"").decode("latin-1"),
                request.headers.get("content-type", ""),
                (await request.body()).hex(),
            ],
            separators=(",", ":"),
        ).encode()
    ).hexdigest()

    try:
        stored, _, lock_token = await cache.get_or_acquire_lock(
            key,
            lock_ttl_seconds=settings.cache_lock_ttl_seconds,
        )

    except Exception:  # noqa: BLE001 - a cache failure must never fail the route
        logger.warning("Idempotency cache unavailable; executing normally")

        return None, None

    if stored is not None:
        if not isinstance(stored, dict) or stored.get("fingerprint") != fingerprint:
            raise HTTPException(409, "Idempotency-Key payload mismatch")

        return stored.get("value"), None

    if lock_token is None:
        raise HTTPException(409, "Idempotency-Key request still in flight")

    return None, IdempotencyOwner(key, fingerprint, lock_token)


async def store(
    cache: CacheMaster,
    settings: SharedSettings,
    value: Any,
    owner: IdempotencyOwner | None,
) -> bool:
    """Publish an owned JSON value; False means skipped, expired, or unavailable.

    Model encoding is explicit and independent of FastAPI response-model
    filtering: callers must pass the value they intend to replay.
    """

    if owner is None or value is None or isinstance(value, Response):
        return False

    try:
        encoded = jsonable_encoder(value)
        # Validate even when only the memory tier is configured.
        json.dumps(encoded, allow_nan=False)
        published = await cache.set_and_release_lock(
            owner.key,
            {"fingerprint": owner.fingerprint, "value": encoded},
            settings.idempotency_ttl_seconds,
            owner.lock_token,
        )

        if not published:
            logger.warning("Idempotency value was not published")

        return bool(published)

    except Exception:  # noqa: BLE001 - a cache failure must never fail the route
        logger.warning("Idempotency value could not be cached")

        return False
