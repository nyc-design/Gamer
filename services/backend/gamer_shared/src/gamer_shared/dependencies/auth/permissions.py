# gamer_shared/dependencies/auth/permissions.py

"""Code-owned authorization policy for Gamer backend services.

ZITADEL authenticates a workload and gives it an immutable subject. This module
maps that logical service identity to the permissions Gamer grants it. The
policy is deliberately version-controlled here instead of being encoded as
OAuth scopes or duplicated across ZITADEL environments.

Provisional: the permissions and grants below were not designed. They were
derived from the calls between APIs that the LikeC4 model shows
(``.likec4/models/backend``), one grant per modelled call, so a service can do
nothing the model does not show it doing. Review them when the first route
guard is written.
"""

from __future__ import annotations

from collections.abc import Iterable
from enum import StrEnum

from gamer_shared.core.services import Service


class Permission(StrEnum):
    LIBRARY_READ = "library:read"
    LIBRARY_WRITE = "library:write"

    GAMES_READ = "games:read"

    SAVES_READ = "saves:read"
    SAVES_WRITE = "saves:write"

    RUNTIME_READ = "runtime:read"
    RUNTIME_WRITE = "runtime:write"

    STORAGE_READ = "storage:read"
    STORAGE_WRITE = "storage:write"
    STORAGE_RESOLVE = "storage:resolve"

    CREDENTIALS_READ = "credentials:read"
    CREDENTIALS_WRITE = "credentials:write"


SERVICE_GRANTS: dict[Service, frozenset[Permission]] = {
    # The BFF: reads the library and game details, manages save slots, and starts and manages sessions.
    Service.CLIENT_API: frozenset(
        {
            Permission.LIBRARY_READ,
            Permission.LIBRARY_WRITE,
            Permission.GAMES_READ,
            Permission.SAVES_READ,
            Permission.SAVES_WRITE,
            Permission.RUNTIME_READ,
            Permission.RUNTIME_WRITE,
        }
    ),
    Service.CREDENTIALS_API: frozenset(),
    Service.GAMES_API: frozenset(),
    # Gets presigned URLs for game files.
    Service.LIBRARY_API: frozenset({Permission.STORAGE_RESOLVE}),
    Service.ROMM_API: frozenset(),
    # Checks a session's games, checks out and finalizes its save, and gets presigned URLs for the session WebDAV.
    Service.RUNTIME_API: frozenset(
        {
            Permission.LIBRARY_READ,
            Permission.SAVES_READ,
            Permission.SAVES_WRITE,
            Permission.STORAGE_RESOLVE,
        }
    ),
    # Stores save files.
    Service.SAVES_API: frozenset(
        {
            Permission.STORAGE_READ,
            Permission.STORAGE_WRITE,
        }
    ),
    # Gets provider credentials.
    Service.STORAGE_API: frozenset({Permission.CREDENTIALS_READ}),
}


def permissions_for(service: Service) -> frozenset[Permission]:
    return SERVICE_GRANTS[service]


def missing_permissions(
    granted: Iterable[Permission], required: Iterable[Permission]
) -> frozenset[Permission]:
    return frozenset(required) - frozenset(granted)
