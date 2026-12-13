from __future__ import annotations

from dataclasses import dataclass

import pytest
from gamer_shared.dependencies.auth.permissions import (
    Permission,
    Service,
    permissions_for,
)
from gamer_shared.dependencies.auth.principals import (
    BasePrincipal,
    ServicePrincipal,
    service_principal_from_claims,
)


def test_service_principal_gets_code_owned_permissions() -> None:
    claims = {
        "sub": "service-subject",
        "scope": "attacker:chosen",
        "preferred_username": "mutable-name",
    }

    principal = service_principal_from_claims(
        claims, service=Service.RUNTIME_API, on_behalf_of="user-42"
    )

    assert isinstance(principal, ServicePrincipal)
    assert principal.service is Service.RUNTIME_API
    assert principal.service_name == "runtime-api"
    assert principal.on_behalf_of == "user-42"
    assert principal.permissions == permissions_for(Service.RUNTIME_API)
    assert Permission.STORAGE_RESOLVE in principal.permissions
    assert "attacker:chosen" not in principal.permissions


def test_principal_permission_helpers() -> None:
    principal = ServicePrincipal(
        subject="svc",
        service=Service.RUNTIME_API,
        permissions=frozenset({Permission.STORAGE_RESOLVE}),
    )

    assert principal.has_permissions({Permission.STORAGE_RESOLVE})
    assert principal.missing_permissions(
        {Permission.STORAGE_RESOLVE, Permission.LIBRARY_WRITE}
    ) == frozenset({Permission.LIBRARY_WRITE})


def test_actor_key_attributes_delegated_calls_to_the_user() -> None:
    # client-api forwarding a user is that user, not one platform-wide actor.
    assert (
        ServicePrincipal(
            subject="svc", service=Service.CLIENT_API, on_behalf_of="u1"
        ).actor_key
        == "user:u1"
    )

    # A service acting for itself -- transfer jobs, cron, DBOS recovery.
    assert (
        ServicePrincipal(subject="svc", service=Service.SAVES_API).actor_key
        == "service:saves-api"
    )


def test_user_id_is_the_user_a_service_acts_for() -> None:
    assert (
        ServicePrincipal(
            subject="svc", service=Service.CLIENT_API, on_behalf_of="u1"
        ).user_id
        == "u1"
    )
    assert ServicePrincipal(subject="svc", service=Service.SAVES_API).user_id is None


@pytest.mark.parametrize("service", list(Service))
def test_every_service_has_an_explicit_grant(service: Service) -> None:
    assert isinstance(permissions_for(service), frozenset)


def test_a_principal_class_of_another_service_says_who_it_is_attributed_to() -> None:
    # client-api builds its own principal for a signed-in user on BasePrincipal.
    @dataclass(frozen=True, slots=True, kw_only=True)
    class SignedInUser(BasePrincipal):
        @property
        def actor_key(self) -> str:
            return f"user:{self.subject}"

    assert SignedInUser(kind="user", subject="u1").actor_key == "user:u1"

    with pytest.raises(NotImplementedError):
        BasePrincipal(kind="user", subject="u1").actor_key  # noqa: B018 - reading the property is what raises
