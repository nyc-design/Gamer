# gamer_shared/http/internal_transport.py

"""Authenticated service-to-service HTTP.

``runtime.internal_transport`` calls another Gamer service by name, with
this service's ZITADEL token attached and the acting user forwarded::

    from gamer_shared.core.services import Service

    response = await runtime.internal_transport.post(
        Service.LIBRARY_API,
        "/jobs",
        json=payload,
        on_behalf_of=principal.user_id,
        idempotency_key=key,
    )

    async with runtime.internal_transport.stream(Service.LIBRARY_API, "GET", f"/jobs/{job_id}/events") as events:
        async for line in events.aiter_lines():
            ...

The base URL comes from ``<SERVICE>_API_URL``. The transport alone sets the
identity headers: ``on_behalf_of`` is sent as ``X-User-Id`` (the callee reads it
back as ``principal.on_behalf_of``), ``idempotency_key`` as
``Idempotency-Key``, and the current request's id as ``X-Request-Id``. Whether that is the parent request's key or a derived
child key is the caller's decision. Leave ``on_behalf_of`` out for work a
service does for itself (cron, DBOS recovery, transfer jobs).

Raw bytes go out as ``content=``, either whole as ``bytes`` or in chunks as an
async iterable, and ``stream`` hands back a response whose body the caller reads
in chunks with ``aiter_bytes()``. So a large file passes through without being
held in memory::

    async with runtime.internal_transport.stream(
        Service.SAVES_API, "POST", f"/api/saves/slots/{slot_id}/versions", content=chunks
    ) as response:
        ...

A 401 is retried exactly once on a freshly minted service token, which covers a
token revoked or rotated before its expiry. A request whose ``content`` is an
async iterable is the exception: the first attempt consumes the chunks, so the
401 is raised and the caller sends the request again. Nothing else is retried, so a
mutation never runs twice on a timeout or 5xx. Any other non-2xx raises
:class:`httpx.HTTPStatusError` with the body already read.
``get_all_pages`` walks a paginated endpoint to its end. Trace context is
propagated by the OpenTelemetry httpx instrumentation, not here.

Requests go through the token provider's own client, so a service holds one
connection pool and token renewal stays in one place.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any, cast

import httpx

from gamer_shared.core.services import Service
from gamer_shared.core.settings import SharedSettings
from gamer_shared.dependencies.auth.authorization_dependencies import USER_ID_HEADER
from gamer_shared.dependencies.idempotency import IDEMPOTENCY_KEY_HEADER
from gamer_shared.http.token_provider import TokenProvider
from gamer_shared.middleware.request_context import REQUEST_ID_HEADER, request_id_var
from gamer_shared.pagination import MAX_LIMIT, Page

# Set only by the transport, so there is one authoritative path for identity.
RESERVED_HEADERS = (
    "Authorization",
    USER_ID_HEADER,
    IDEMPOTENCY_KEY_HEADER,
    REQUEST_ID_HEADER,
)


class InternalTransport:
    """Calls other Gamer services as this service."""

    def __init__(self, settings: SharedSettings, token_provider: TokenProvider) -> None:
        self.settings = settings
        self.token_provider = token_provider

    async def request(
        self,
        service: Service,
        method: str,
        path: str,
        *,
        on_behalf_of: str | None = None,
        idempotency_key: str | None = None,
        **kwargs: Any,
    ) -> httpx.Response:
        """Send ``method path`` to ``service`` and read the whole body.

        Other keyword arguments (``json=``, ``params=``, ``timeout=``, ...) go to httpx.
        """

        async with self.stream(
            service,
            method,
            path,
            on_behalf_of=on_behalf_of,
            idempotency_key=idempotency_key,
            **kwargs,
        ) as response:
            await response.aread()

        return response

    @asynccontextmanager
    async def stream(
        self,
        service: Service,
        method: str,
        path: str,
        *,
        on_behalf_of: str | None = None,
        idempotency_key: str | None = None,
        **kwargs: Any,
    ) -> AsyncIterator[httpx.Response]:
        """Like :meth:`request`, but yields the response before its body is read (SSE, large payloads)."""

        headers = httpx.Headers(kwargs.pop("headers", None))

        if any(name in headers for name in RESERVED_HEADERS):
            raise ValueError(
                f"{', '.join(RESERVED_HEADERS)} are set by the transport, not passed in headers"
            )

        if on_behalf_of:
            headers[USER_ID_HEADER] = on_behalf_of

        if idempotency_key:
            headers[IDEMPOTENCY_KEY_HEADER] = idempotency_key

        # One id across services; set by RequestContextMiddleware.
        if request_id := request_id_var.get():
            headers[REQUEST_ID_HEADER] = request_id

        # Chunks given as an iterable are consumed by the first attempt, so only a body held whole can be sent again after a 401.
        replayable = isinstance(kwargs.get("content"), bytes | str | None)

        kwargs.setdefault("timeout", self.settings.internal_http_timeout_seconds)

        url = f"{self.settings.internal_service_url(service)}/{path.lstrip('/')}"
        client = cast(httpx.AsyncClient, self.token_provider.client)

        for attempt in range(2):
            await self.token_provider.authorize()

            async with client.stream(
                method, url, headers=headers, **kwargs
            ) as response:
                if response.status_code == httpx.codes.UNAUTHORIZED and attempt == 0:
                    await self.token_provider.invalidate(
                        _bearer_token(response.request)
                    )

                    if replayable:
                        await response.aclose()

                        continue

                if response.is_error:
                    await response.aread()
                    response.raise_for_status()

                yield response

                return

    async def get(self, service: Service, path: str, **kwargs: Any) -> httpx.Response:
        return await self.request(service, "GET", path, **kwargs)

    async def get_all_pages(
        self, service: Service, path: str, *, page_key: str | None = None, **kwargs: Any
    ) -> list[Any]:
        """Every item of a paginated ``GET``, fetched page by page.

        The endpoint must answer with the shared ``Page`` envelope, either as
        the whole body or under ``page_key``. Items come back as parsed JSON;
        the caller validates them into its contract model.
        """

        params = dict(kwargs.pop("params", None) or {})
        items: list[Any] = []

        while True:
            response = await self.get(
                service,
                path,
                params={**params, "limit": MAX_LIMIT, "offset": len(items)},
                **kwargs,
            )
            body = response.json()
            page = Page[Any].model_validate(body[page_key] if page_key else body)
            items += page.items

            # An empty page also ends it: a listing that shrank mid-walk would
            # otherwise never reach its first total.
            if not page.items or len(items) >= page.total:
                return items

    async def post(self, service: Service, path: str, **kwargs: Any) -> httpx.Response:
        return await self.request(service, "POST", path, **kwargs)

    async def put(self, service: Service, path: str, **kwargs: Any) -> httpx.Response:
        return await self.request(service, "PUT", path, **kwargs)

    async def patch(self, service: Service, path: str, **kwargs: Any) -> httpx.Response:
        return await self.request(service, "PATCH", path, **kwargs)

    async def delete(
        self, service: Service, path: str, **kwargs: Any
    ) -> httpx.Response:
        return await self.request(service, "DELETE", path, **kwargs)


def _bearer_token(request: httpx.Request) -> str:
    """The token actually sent, which may differ from the provider's by now."""

    return request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
