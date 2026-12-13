# gamer_shared/middleware/exception_handlers.py

"""Consistent error responses for shared errors and failed downstream calls.

Every error body is ``{"detail": "..."}``, the shape FastAPI's own
``HTTPException`` uses, so clients parse one format. Routes still raise
``HTTPException`` for their own 4xx; these handlers cover what would otherwise
escape as a 500 or leak internals:

======================================  ======  ================================
``AuthenticationError``                 401     with ``WWW-Authenticate: Bearer``
``AuthorizationError``                  403
``ConfigurationError`` / other ours     500     generic detail, logged
``httpx.HTTPStatusError`` 404           404     the resource is not there
``httpx.HTTPStatusError`` 429           503     the dependency is rate limiting
                                                us; its ``Retry-After`` is kept
``httpx.HTTPStatusError`` other         502     including a downstream 401/403,
                                                which is our credential's fault
``httpx.TimeoutException``              504
``httpx.TransportError``                502
anything else                           500     generic detail, traceback logged
======================================  ======  ================================

A failed internal or external call logs its host and status, never the URL's
query, where providers such as TMDB put API keys.
"""

from __future__ import annotations

import httpx
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from gamer_shared.core.errors import AuthenticationError, AuthorizationError, GamerError
from gamer_shared.core.logging import get_logger
from gamer_shared.middleware.request_context import REQUEST_ID_HEADER, request_id_var

logger = get_logger(__name__)


def install_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(GamerError, _gamer_error)  # pyright: ignore[reportArgumentType]
    app.add_exception_handler(httpx.HTTPStatusError, _upstream_status)  # pyright: ignore[reportArgumentType]
    app.add_exception_handler(httpx.TransportError, _upstream_unreachable)  # pyright: ignore[reportArgumentType]
    app.add_exception_handler(Exception, _unhandled)


async def _gamer_error(_request: Request, exc: GamerError) -> JSONResponse:
    if isinstance(exc, AuthenticationError):
        return _error(
            status.HTTP_401_UNAUTHORIZED,
            "Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if isinstance(exc, AuthorizationError):
        return _error(status.HTTP_403_FORBIDDEN, "Forbidden")

    logger.error(
        "Shared infrastructure error", error_type=type(exc).__name__, error=str(exc)
    )

    return _error(status.HTTP_500_INTERNAL_SERVER_ERROR, "Internal server error")


async def _upstream_status(
    _request: Request, exc: httpx.HTTPStatusError
) -> JSONResponse:
    upstream = exc.response.status_code
    host = exc.request.url.host

    logger.warning(
        "Upstream call failed", host=host, path=exc.request.url.path, status=upstream
    )

    if upstream == status.HTTP_404_NOT_FOUND:
        return _error(status.HTTP_404_NOT_FOUND, "Not found")

    if upstream == status.HTTP_429_TOO_MANY_REQUESTS:
        retry_after = exc.response.headers.get("Retry-After")

        return _error(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            f"Upstream rate limited: {host}",
            headers={"Retry-After": retry_after} if retry_after else None,
        )

    return _error(status.HTTP_502_BAD_GATEWAY, f"Upstream error: {host}")


async def _upstream_unreachable(
    _request: Request, exc: httpx.TransportError
) -> JSONResponse:
    host = exc.request.url.host if _has_request(exc) else "unknown"
    timed_out = isinstance(exc, httpx.TimeoutException)

    logger.warning("Upstream unreachable", host=host, error_type=type(exc).__name__)

    if timed_out:
        return _error(status.HTTP_504_GATEWAY_TIMEOUT, f"Upstream timed out: {host}")

    return _error(status.HTTP_502_BAD_GATEWAY, f"Upstream unreachable: {host}")


async def _unhandled(_request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled error", error_type=type(exc).__name__, exc_info=exc)

    # Starlette runs this handler outside every middleware, so the request id
    # has to be added here rather than by RequestContextMiddleware.
    request_id = request_id_var.get()

    return _error(
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        "Internal server error",
        headers={REQUEST_ID_HEADER: request_id} if request_id else None,
    )


def _error(
    status_code: int, detail: str, *, headers: dict[str, str] | None = None
) -> JSONResponse:
    return JSONResponse({"detail": detail}, status_code=status_code, headers=headers)


def _has_request(exc: httpx.TransportError) -> bool:
    try:
        exc.request  # noqa: B018 — raises RuntimeError when httpx never attached one

    except RuntimeError:
        return False

    return True
