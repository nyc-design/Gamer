# gamer_shared/core/errors.py

"""Error types raised by gamer_shared itself.

``middleware.exception_handlers`` turns them into HTTP responses. Routes raise
FastAPI's ``HTTPException`` for their own 4xx rather than adding types here.
"""

from __future__ import annotations


class GamerError(Exception):
    """Base class for every error raised by gamer_shared."""


class ConfigurationError(GamerError):
    """A service is missing configuration it needs to operate (raised at boot)."""


class AuthenticationError(GamerError):
    """A bearer token is missing, malformed, expired, or otherwise unusable."""


class AuthorizationError(GamerError):
    """A valid principal is missing one or more required scopes."""

    def __init__(
        self, message: str, *, missing_scopes: frozenset[str] | None = None
    ) -> None:
        super().__init__(message)

        self.missing_scopes = missing_scopes or frozenset()
