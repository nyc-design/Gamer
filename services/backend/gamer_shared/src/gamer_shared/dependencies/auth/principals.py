# gamer_shared/dependencies/auth/principals.py

"""The authenticated callers of Gamer services.

Between services the only caller is another service. ZITADEL authenticates it,
and it is accepted only when its immutable subject is mapped to a logical
:class:`Service` in environment configuration; its permissions then come
exclusively from the code-owned grant matrix. The user a call is for travels
beside the service token as ``X-User-Id``.

End users are not modelled here. Only client-api accepts an end user's login,
and it turns that login into a Gamer user id with its own principal class,
built on :class:`BasePrincipal` so rate limiting and idempotency accept it.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from typing import Any, Literal

from gamer_shared.core.services import Service
from gamer_shared.dependencies.auth.permissions import Permission, permissions_for

PrincipalKind = Literal["user", "service"]


@dataclass(frozen=True, slots=True, kw_only=True)
class BasePrincipal:
    kind: PrincipalKind
    subject: str
    permissions: frozenset[Permission] = frozenset()
    claims: Mapping[str, Any] = field(default_factory=dict, repr=False)

    @property
    def actor_key(self) -> str:
        """Who the request is attributed to, for quotas and logs. Each kind of principal says how."""

        raise NotImplementedError

    def has_permissions(self, required: Iterable[Permission]) -> bool:
        return frozenset(required) <= self.permissions

    def missing_permissions(
        self, required: Iterable[Permission]
    ) -> frozenset[Permission]:
        return frozenset(required) - self.permissions


@dataclass(frozen=True, slots=True, kw_only=True)
class ServicePrincipal(BasePrincipal):
    kind: PrincipalKind = "service"
    service: Service
    on_behalf_of: str | None = None

    @property
    def service_name(self) -> str:
        return self.service.value

    @property
    def user_id(self) -> str | None:
        """The user this service acts for, from ``X-User-Id``."""

        return self.on_behalf_of

    @property
    def actor_key(self) -> str:
        """The user this service acts for, else the service itself.

        Almost every user-facing call arrives through client-api on a service
        token, so attributing it to the service would lump every user together.
        """

        return (
            f"user:{self.on_behalf_of}"
            if self.on_behalf_of
            else f"service:{self.service_name}"
        )


def service_principal_from_claims(
    claims: Mapping[str, Any], *, service: Service, on_behalf_of: str | None = None
) -> ServicePrincipal:
    return ServicePrincipal(
        subject=str(claims.get("sub", "")),
        permissions=permissions_for(service),
        claims=dict(claims),
        service=service,
        on_behalf_of=on_behalf_of,
    )
