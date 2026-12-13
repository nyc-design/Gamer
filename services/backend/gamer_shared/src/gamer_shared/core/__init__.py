"""Core building blocks: settings, errors, logging."""

from gamer_shared.core.errors import (
    AuthenticationError,
    AuthorizationError,
    ConfigurationError,
    GamerError,
)
from gamer_shared.core.settings import Environment, SharedSettings

__all__ = [
    "AuthenticationError",
    "AuthorizationError",
    "ConfigurationError",
    "Environment",
    "GamerError",
    "SharedSettings",
]
