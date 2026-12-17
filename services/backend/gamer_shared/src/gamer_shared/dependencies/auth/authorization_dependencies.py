# gamer_shared/dependencies/auth/authorization_dependencies.py

"""Who is calling, and route guards built on it.

:class:`Authorizer` is the object a service holds (as ``runtime.auth``). Its
:meth:`~Authorizer.get_principal` dependency takes the bearer token, verifies
it with :class:`~gamer_shared.dependencies.auth.token_verifier.TokenVerifier`,
and turns the claims into a principal; the guards check that principal against
the code-owned permission matrix::

    @router.get(
        "/internal/files/{file_id}",
        dependencies=[Depends(runtime.auth.require_permission(Permission.STORAGE_READ))],
    )
    async def get_file(file_id: str):
        ...

Only our own services get in. A token is one of our services when its immutable
``sub`` is listed in ``ZITADEL_SERVICE_IDENTITIES``. Anything else is rejected,
an end user's token included: a user's ZITADEL subject is not their Gamer
user id, so only client-api accepts user logins (with its own guard) and every
other service learns the user from the ``X-User-Id`` a service sends.

Every guard depends on :meth:`Authorizer.get_principal`. Bound methods of one
instance compare equal, so FastAPI's per-request dependency cache verifies the
token once however many guards a route stacks.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable, Mapping
from typing import Annotated, Any

import structlog
from fastapi import Depends, Header, HTTPException, Request, Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from gamer_shared.core.errors import AuthenticationError
from gamer_shared.core.logging import get_logger
from gamer_shared.core.settings import SharedSettings
from gamer_shared.dependencies.auth.permissions import Permission, missing_permissions
from gamer_shared.dependencies.auth.principals import (
    ServicePrincipal,
    service_principal_from_claims,
)
from gamer_shared.dependencies.auth.token_verifier import TokenVerifier

logger = get_logger(__name__)

USER_ID_HEADER = "X-User-Id"

UserIdHeader = Annotated[str | None, Header(alias=USER_ID_HEADER)]

# auto_error=False so a missing token is our 401 with WWW-Authenticate, not
# FastAPI's 403. Security() also documents bearer auth in OpenAPI.
bearer_scheme = HTTPBearer(auto_error=False)

BearerCredentials = Annotated[
    HTTPAuthorizationCredentials | None, Security(bearer_scheme)
]

PrincipalDependency = Callable[..., Awaitable[ServicePrincipal]]


class Authorizer:
    """Verifies the caller into a principal and guards routes with permissions."""

    def __init__(self, settings: SharedSettings, verifier: TokenVerifier) -> None:
        self.settings = settings
        self.verifier = verifier

    async def get_principal(
        self,
        request: Request,
        credentials: BearerCredentials = None,
        x_user_id: UserIdHeader = None,
    ) -> ServicePrincipal:
        """The shared dependency every guard is built on."""

        principal = self._principal_from(await self._verify(credentials), x_user_id)

        # Published for code that needs the caller without being a dependency
        # itself; idempotency scopes its cache key on it.
        request.state.principal = principal
        structlog.contextvars.bind_contextvars(actor=principal.actor_key)

        return principal

    async def _verify(
        self, credentials: HTTPAuthorizationCredentials | None
    ) -> dict[str, Any]:
        if credentials is None or not credentials.credentials:
            raise _unauthorized("Missing bearer token")

        try:
            return await self.verifier.verify(credentials.credentials)

        except AuthenticationError as exc:
            logger.info("Rejected bearer token", reason=str(exc))

            raise _unauthorized("Invalid bearer token") from exc

        except Exception as exc:
            logger.warning("Token verification failed", error=str(exc))

            raise _unauthorized("Invalid bearer token") from exc

    def _principal_from(
        self, claims: Mapping[str, Any], x_user_id: str | None
    ) -> ServicePrincipal:
        subject = str(claims.get("sub", ""))
        service = self.settings.zitadel_service_identities.get(subject)

        if service is None:
            logger.info("Rejected untrusted identity", subject=subject)

            raise _unauthorized("Untrusted identity")

        return service_principal_from_claims(
            claims, service=service, on_behalf_of=x_user_id
        )

    def require_permission(self, *permissions: Permission) -> PrincipalDependency:
        """Guard a route with permissions from the code-owned grant matrix."""

        required = frozenset(permissions)

        async def authorized_principal(
            principal: ServicePrincipal = Depends(self.get_principal),
        ) -> ServicePrincipal:
            missing = missing_permissions(principal.permissions, required)

            if missing:
                logger.info(
                    "Rejected principal missing permissions", subject=principal.subject
                )

                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Missing permissions: {sorted(permission.value for permission in missing)}",
                )

            return principal

        return authorized_principal

    def require_user_id(
        self, *permissions: Permission
    ) -> Callable[..., Awaitable[str]]:
        """Guard like ``require_permission`` and hand the route the user the call is for.

        For routes that only make sense for one user's data. The user is the
        ``X-User-Id`` a service sends beside its own token, never read from a
        token: a call without the header is a 400, and a caller that is not a
        service is a 403.

            async def file_details(user_id: str = Depends(runtime.auth.require_user_id(Permission.STORAGE_READ))):
        """

        async def user_id(
            principal: ServicePrincipal = Depends(
                self.require_permission(*permissions)
            ),
        ) -> str:
            if not isinstance(principal, ServicePrincipal):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Service token required",
                )

            if not principal.user_id or not principal.user_id.strip():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"{USER_ID_HEADER} header required",
                )

            return principal.user_id

        return user_id

    def require_service(self) -> Callable[..., Awaitable[ServicePrincipal]]:
        """Guard a route that any Gamer service may call, with no permission of its own."""

        async def service_principal(
            principal: ServicePrincipal = Depends(self.get_principal),
        ) -> ServicePrincipal:
            if not isinstance(principal, ServicePrincipal):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Service token required",
                )

            return principal

        return service_principal


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )
