"""Shared limit/offset pagination for list endpoints."""

from gamer_shared.pagination.pagination_models import (
    DEFAULT_LIMIT,
    MAX_LIMIT,
    Page,
    PageParams,
    PageQuery,
)

__all__ = [
    "DEFAULT_LIMIT",
    "MAX_LIMIT",
    "Page",
    "PageParams",
    "PageQuery",
]
