# gamer_shared/http/external_requests.py

"""HTTP to third-party APIs that have no SDK worth using (Real-Debrid, Torbox, TMDB, ...).

``runtime.external_requests`` is one pooled httpx client per service. Provider
modules own their base URLs and payload shapes; this owns how a call is made::

    RD_API = "https://api.real-debrid.com/rest/1.0"

    response = await runtime.external_requests.get(
        f"{RD_API}/torrents",
        bearer=rd_token,
        params={"limit": 100},
        retry=Retry(),      # opt in: backoff on 429 / 5xx / connection errors
        cache_ttl=30,       # opt in: reuse the response through runtime.cache, one caller fetching at a time
    )
    torrents = response.json()

    async with runtime.external_requests.stream("GET", download_url) as response:
        async for chunk in response.aiter_bytes():
            ...

``bearer`` sets ``Authorization: Bearer ...`` for the per-user tokens most
providers take; anything else (API keys, Basic auth) goes in ``headers=``,
``params=`` or ``auth=`` as httpx accepts them. A non-2xx raises
:class:`httpx.HTTPStatusError` with the body read. Calls are traced by the
OpenTelemetry httpx instrumentation like internal ones.

Retries and caching are both off by default. A retried request is sent again
as is, so only opt a mutation in when the provider makes it safe to repeat.

This is deliberately separate from ``internal_transport``: a Gamer service
token or ``X-User-Id`` must never reach a third party.
"""

from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import random
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass
from email.utils import parsedate_to_datetime
from typing import Any, Literal

import httpx

from gamer_shared.cache.cache_master import CacheMaster
from gamer_shared.core.logging import get_logger
from gamer_shared.core.settings import SharedSettings

logger = get_logger(__name__)


@dataclass(frozen=True, slots=True, kw_only=True)
class Retry:
    """How to retry a provider call; ``Retry()`` is a sensible default.

    ``attempts`` counts the first try. Between tries the wait is ``backoff``:
    ``exponential`` doubles from ``base_delay`` with full jitter, so a fleet of
    instances hitting one rate limit spreads out instead of retrying in step;
    ``constant`` waits ``base_delay`` every time. A provider's ``Retry-After``
    wins when present, since it knows when its window reopens. Every wait is
    capped at ``max_delay``.
    """

    attempts: int = 3
    backoff: Literal["exponential", "constant"] = "exponential"
    base_delay: float = 0.5
    max_delay: float = 30.0
    statuses: frozenset[int] = frozenset({429, 500, 502, 503, 504})
    on_connection_errors: bool = True
    respect_retry_after: bool = True

    def delay(self, attempt: int, response: httpx.Response | None) -> float:
        """Seconds to wait after ``attempt`` (1-based) failed with ``response``."""

        retry_after = (
            _retry_after_seconds(response)
            if self.respect_retry_after and response is not None
            else None
        )

        if retry_after is not None:
            return min(retry_after, self.max_delay)

        if self.backoff == "constant":
            return min(self.base_delay, self.max_delay)

        return random.uniform(
            0, min(self.base_delay * 2 ** (attempt - 1), self.max_delay)
        )


class ExternalRequests:
    """Calls third-party APIs over one shared connection pool."""

    def __init__(self, settings: SharedSettings, cache: CacheMaster) -> None:
        self.settings = settings
        self.cache = cache
        self.client = httpx.AsyncClient(
            timeout=settings.external_http_timeout_seconds,
            headers={"User-Agent": f"Gamer/{settings.service_name}"},
        )

    async def request(
        self,
        method: str,
        url: str,
        *,
        bearer: str | None = None,
        retry: Retry | None = None,
        cache_ttl: float | None = None,
        **kwargs: Any,
    ) -> httpx.Response:
        """Send ``method url`` and read the whole body; other keyword arguments go to httpx.

        ``cache_ttl`` keeps a successful response for that many seconds in
        ``runtime.cache`` (encrypted when it reaches Redis). The key covers the
        method, URL, query, headers including the bearer, and body, so one
        user's response is never served to another.

        A cached call goes through ``get_or_acquire_lock``: of several callers
        asking for the same thing at once, in this process or on another
        instance, one calls the provider and the rest wait for what it stores.
        A caller that has waited a full timeout without an answer makes the
        call itself, so the cache can slow a call down but never fail it.
        """

        key = self._cache_key(method, url, bearer, kwargs) if cache_ttl else None
        lock_owner = None

        if key is not None:
            timeout_seconds = self.settings.external_http_timeout_seconds
            cached, _, lock_owner = await self.cache.wait_or_claim(
                key,
                timeout_seconds=timeout_seconds,
                poll_interval_seconds=0.1,
                lock_ttl_seconds=timeout_seconds,
                encrypted=True,
            )

            if cached is not None:
                return _response_from_cache(cached, method, url)

        try:
            async with self.stream(
                method, url, bearer=bearer, retry=retry, **kwargs
            ) as response:
                await response.aread()

        except BaseException:
            # Nothing to store: let the next caller try straight away.
            if key is not None and lock_owner is not None:
                await self.cache.release_lock(key, lock_owner)

            raise

        if key is not None and lock_owner is not None:
            await self.cache.set_and_release_lock(
                key, _response_to_cache(response), cache_ttl, lock_owner, encrypt=True
            )

        return response

    @asynccontextmanager
    async def stream(
        self,
        method: str,
        url: str,
        *,
        bearer: str | None = None,
        retry: Retry | None = None,
        **kwargs: Any,
    ) -> AsyncIterator[httpx.Response]:
        """Like :meth:`request`, but yields the response before its body is read (downloads, probes).

        Retries happen before anything is yielded, so a stream is never restarted midway.
        """

        if bearer:
            kwargs["headers"] = httpx.Headers(kwargs.get("headers"))
            kwargs["headers"]["Authorization"] = f"Bearer {bearer}"

        attempts = retry.attempts if retry else 1
        yielded = False

        for attempt in range(1, attempts + 1):
            last = attempt == attempts

            try:
                async with self.client.stream(method, url, **kwargs) as response:
                    if response.is_error:
                        await response.aread()

                        if (
                            not last
                            and retry
                            and response.status_code in retry.statuses
                        ):
                            await self._wait(retry, attempt, response, url)

                            continue

                        response.raise_for_status()

                    yielded = True
                    yield response

                    return

            except httpx.TransportError:
                # Once the caller holds the stream, a read failure is theirs.
                if yielded or last or not (retry and retry.on_connection_errors):
                    raise

                await self._wait(retry, attempt, None, url)

    async def _wait(
        self, retry: Retry, attempt: int, response: httpx.Response | None, url: str
    ) -> None:
        delay = retry.delay(attempt, response)

        logger.info(
            "Retrying external request",
            host=httpx.URL(url).host,
            attempt=attempt,
            status=response.status_code if response is not None else None,
            delay_seconds=round(delay, 2),
        )

        await asyncio.sleep(delay)

    def _cache_key(
        self, method: str, url: str, bearer: str | None, kwargs: dict[str, Any]
    ) -> str:
        """Digest of everything that can change the answer, credentials included."""

        request = self.client.build_request(
            method,
            url,
            **{
                name: kwargs[name]
                for name in (
                    "params",
                    "headers",
                    "cookies",
                    "content",
                    "data",
                    "files",
                    "json",
                )
                if name in kwargs
            },
        )
        parts = [
            request.method,
            str(request.url),
            sorted(
                (name.lower(), value)
                for name, value in request.headers.multi_items()
                if name.lower() != "content-length"
            ),
            bearer or "",
            repr(kwargs.get("auth")),
            request.read().hex(),
        ]
        digest = hashlib.sha256(
            json.dumps(parts, separators=(",", ":")).encode()
        ).hexdigest()

        return f"{self.settings.environment}:external:{digest}"

    async def get(self, url: str, **kwargs: Any) -> httpx.Response:
        return await self.request("GET", url, **kwargs)

    async def post(self, url: str, **kwargs: Any) -> httpx.Response:
        return await self.request("POST", url, **kwargs)

    async def put(self, url: str, **kwargs: Any) -> httpx.Response:
        return await self.request("PUT", url, **kwargs)

    async def patch(self, url: str, **kwargs: Any) -> httpx.Response:
        return await self.request("PATCH", url, **kwargs)

    async def delete(self, url: str, **kwargs: Any) -> httpx.Response:
        return await self.request("DELETE", url, **kwargs)

    async def aclose(self) -> None:
        await self.client.aclose()


def _retry_after_seconds(response: httpx.Response) -> float | None:
    """``Retry-After`` as seconds, from either its delta or HTTP-date form."""

    value = response.headers.get("Retry-After")

    if not value:
        return None

    try:
        return max(0.0, float(value))

    except ValueError:
        pass

    try:
        return max(0.0, parsedate_to_datetime(value).timestamp() - time.time())

    except (TypeError, ValueError):
        return None


def _response_to_cache(response: httpx.Response) -> dict[str, Any]:
    return {
        "status": response.status_code,
        "headers": {
            name: value
            for name, value in response.headers.items()
            if name.lower() in ("content-type", "etag", "last-modified")
        },
        "body": base64.b64encode(response.content).decode("ascii"),
    }


def _response_from_cache(
    cached: dict[str, Any], method: str, url: str
) -> httpx.Response:
    return httpx.Response(
        cached["status"],
        headers=cached["headers"],
        content=base64.b64decode(cached["body"]),
        request=httpx.Request(method, url),
    )
