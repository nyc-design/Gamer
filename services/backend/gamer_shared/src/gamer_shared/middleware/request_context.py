# gamer_shared/middleware/request_context.py

"""A request id on every log line, response and onward internal call.

The id comes from ``X-Request-Id`` when an upstream (Caddy, another Gamer
service) already set one, otherwise it is generated. It is bound into the
structlog context, so every log line in the request carries it, echoed on the
response, and forwarded by ``internal_transport`` so one id spans services.
It is a correlation id, not a credential, so a well-formed incoming value is
trusted as is.

The caller is bound separately, as ``actor``, by ``runtime.auth.get_principal``
once it is known.
"""

from __future__ import annotations

import re
import uuid
from contextvars import ContextVar

import structlog
from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

REQUEST_ID_HEADER = "X-Request-Id"

_VALID_REQUEST_ID = re.compile(r"[A-Za-z0-9._:-]{1,128}")

request_id_var: ContextVar[str | None] = ContextVar("request_id", default=None)


class RequestContextMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)

            return

        incoming = next(
            (
                value.decode("latin-1")
                for name, value in scope["headers"]
                if name == b"x-request-id"
            ),
            None,
        )
        request_id = (
            incoming
            if incoming and _VALID_REQUEST_ID.fullmatch(incoming)
            else uuid.uuid4().hex
        )

        # Each request runs in its own context copy, so clearing at the start
        # is enough. Values stay bound to the end, including for the 500
        # handler Starlette runs outside this middleware.
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(request_id=request_id)
        request_id_var.set(request_id)

        async def send_with_id(message: Message) -> None:
            if message["type"] == "http.response.start":
                MutableHeaders(scope=message)[REQUEST_ID_HEADER] = request_id

            await send(message)

        await self.app(scope, receive, send_with_id)
