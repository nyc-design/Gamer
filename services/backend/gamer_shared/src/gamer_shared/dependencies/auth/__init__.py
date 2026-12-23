"""Inbound auth: token verification, principals, code-owned service policy, and route guards."""

from gamer_shared.core.services import Service
from gamer_shared.dependencies.auth.authorization_dependencies import (
    USER_ID_HEADER,
    Authorizer,
)
from gamer_shared.dependencies.auth.permissions import (
    SERVICE_GRANTS,
    Permission,
    missing_permissions,
    permissions_for,
)
from gamer_shared.dependencies.auth.principals import (
    BasePrincipal,
    ServicePrincipal,
    service_principal_from_claims,
)
from gamer_shared.dependencies.auth.token_verifier import JWKSCache, TokenVerifier

__all__ = [
    "SERVICE_GRANTS",
    "USER_ID_HEADER",
    "Authorizer",
    "BasePrincipal",
    "JWKSCache",
    "Permission",
    "Service",
    "ServicePrincipal",
    "TokenVerifier",
    "missing_permissions",
    "permissions_for",
    "service_principal_from_claims",
]
