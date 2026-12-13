# gamer_shared/middleware/middleware_install.py

"""The one call that wires shared middleware into a service app::

app = FastAPI(lifespan=lifespan)
install_middleware(app)
"""

from __future__ import annotations

from fastapi import FastAPI

from gamer_shared.middleware.exception_handlers import install_exception_handlers
from gamer_shared.middleware.request_context import RequestContextMiddleware
from gamer_shared.middleware.request_logs import RequestLogMiddleware


def install_middleware(app: FastAPI) -> None:
    install_exception_handlers(app)

    # Starlette runs the last-added middleware outermost. The request id must
    # be bound before the access line is written, so it goes on last.
    app.add_middleware(RequestLogMiddleware)
    app.add_middleware(RequestContextMiddleware)
