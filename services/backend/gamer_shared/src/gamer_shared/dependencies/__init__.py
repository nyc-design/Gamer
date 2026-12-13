"""FastAPI dependencies shared by backend services."""

from gamer_shared.dependencies.auth.authorization_dependencies import (
    USER_ID_HEADER,
    Authorizer,
    bearer_scheme,
)
from gamer_shared.dependencies.idempotency import (
    IDEMPOTENCY_KEY_HEADER,
    IdempotencyOwner,
)

__all__ = [
    "IDEMPOTENCY_KEY_HEADER",
    "USER_ID_HEADER",
    "Authorizer",
    "IdempotencyOwner",
    "bearer_scheme",
]
