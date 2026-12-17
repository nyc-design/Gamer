"""Request id, access logs and error responses shared by every service."""

from gamer_shared.middleware.exception_handlers import install_exception_handlers
from gamer_shared.middleware.middleware_install import install_middleware
from gamer_shared.middleware.request_context import (
    REQUEST_ID_HEADER,
    RequestContextMiddleware,
    request_id_var,
)
from gamer_shared.middleware.request_logs import RequestLogMiddleware

__all__ = [
    "REQUEST_ID_HEADER",
    "RequestContextMiddleware",
    "RequestLogMiddleware",
    "install_exception_handlers",
    "install_middleware",
    "request_id_var",
]
