# gamer_shared/middleware/request_logs.py

"""One structured access-log line per request.

Logs the method, the path without its query (provider keys and tokens can sit
there), the status, the duration and, once authenticated, the ``actor``.
``configure_logging`` silences Uvicorn's own access log, so a request is
logged once.
"""

from __future__ import annotations

import time

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from gamer_shared.core.logging import get_logger

logger = get_logger("gamer.access")


class RequestLogMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)

            return

        started = time.perf_counter()
        status = 500

        async def send_with_status(message: Message) -> None:
            nonlocal status

            if message["type"] == "http.response.start":
                status = message["status"]

            await send(message)

        try:
            await self.app(scope, receive, send_with_status)

        finally:
            # An unhandled exception reaches here before Starlette turns it
            # into a 500, which is the status the line then records.
            log = logger.warning if status >= 500 else logger.info
            log(
                "Request completed",
                method=scope["method"],
                path=scope["path"],
                status=status,
                duration_ms=round((time.perf_counter() - started) * 1000, 1),
            )
