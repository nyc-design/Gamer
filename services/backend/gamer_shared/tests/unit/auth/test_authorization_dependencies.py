from __future__ import annotations

from typing import Any

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from gamer_shared.core.errors import AuthenticationError
from gamer_shared.core.settings import SharedSettings
from gamer_shared.dependencies.auth.authorization_dependencies import Authorizer
from gamer_shared.dependencies.auth.permissions import Permission, Service
from gamer_shared.dependencies.auth.principals import BasePrincipal


class StubVerifier:
    def __init__(
        self, claims: dict[str, Any] | None = None, *, error: Exception | None = None
    ) -> None:
        self.settings = SharedSettings(
            ZITADEL_SERVICE_IDENTITIES='{"service-sub": "client-api", "runtime-sub": "runtime-api"}',
        )
        self.claims = claims or {}
        self.error = error
        self.calls = 0

    async def verify(self, token: str) -> dict[str, Any]:
        self.calls += 1

        if self.error is not None:
            raise self.error

        return self.claims


def stub_authorizer(
    claims: dict[str, Any] | None = None, *, error: Exception | None = None
) -> Authorizer:
    verifier = StubVerifier(claims, error=error)

    return Authorizer(verifier.settings, verifier)  # pyright: ignore[reportArgumentType]


def test_missing_bearer_token_is_rejected() -> None:
    app = FastAPI()
    auth = stub_authorizer({})

    @app.get("/me")
    async def me(principal=Depends(auth.get_principal)):
        return {"subject": principal.subject}

    response = TestClient(app).get("/me")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_a_non_bearer_scheme_is_rejected_without_verifying() -> None:
    app = FastAPI()
    auth = stub_authorizer({"sub": "service-sub"})

    @app.get("/me")
    async def me(principal=Depends(auth.get_principal)):
        return {"subject": principal.subject}

    response = TestClient(app).get(
        "/me", headers={"Authorization": "Basic dXNlcjpwYXNz"}
    )

    assert response.status_code == 401
    assert auth.verifier.calls == 0  # type: ignore[attr-defined]


def test_stacked_guards_authenticate_once() -> None:
    app = FastAPI()
    auth = stub_authorizer({"sub": "service-sub"})

    @app.get("/internal")
    async def internal(
        principal=Depends(auth.require_permission(Permission.LIBRARY_READ)),
        service_principal=Depends(auth.require_service()),
    ):
        return {"same_principal": principal is service_principal}

    response = TestClient(app).get(
        "/internal", headers={"Authorization": "Bearer service-token"}
    )

    assert response.status_code == 200
    assert response.json() == {"same_principal": True}
    assert auth.verifier.calls == 1  # type: ignore[attr-defined]


def test_require_permission_authorizes_from_the_code_owned_grants() -> None:
    app = FastAPI()
    auth = stub_authorizer({"sub": "service-sub", "scope": "attacker:chosen"})

    @app.get("/internal")
    async def internal(
        principal=Depends(auth.require_permission(Permission.LIBRARY_READ)),
    ):
        return {
            "service": principal.service,
            "on_behalf_of": principal.on_behalf_of,
            "permissions": sorted(principal.permissions),
        }

    response = TestClient(app).get(
        "/internal",
        headers={"Authorization": "Bearer service-token", "X-User-Id": "user-42"},
    )

    assert response.status_code == 200
    assert response.json()["service"] == Service.CLIENT_API
    assert response.json()["on_behalf_of"] == "user-42"
    assert Permission.LIBRARY_READ in response.json()["permissions"]
    assert "attacker:chosen" not in response.json()["permissions"]


def test_require_permission_rejects_a_service_without_the_grant() -> None:
    app = FastAPI()
    auth = stub_authorizer({"sub": "runtime-sub"})

    @app.get("/internal")
    async def internal(
        principal=Depends(auth.require_permission(Permission.LIBRARY_WRITE)),
    ):
        return {"service": principal.service}

    response = TestClient(app).get(
        "/internal", headers={"Authorization": "Bearer token"}
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Missing permissions: ['library:write']"


def test_an_end_user_token_is_rejected() -> None:
    # A verified ZITADEL token of a real user, from our own web app. Its subject is not a Gamer user id, so no shared guard lets it in.
    app = FastAPI()
    auth = stub_authorizer({"sub": "zitadel-user-1", "azp": "gamer-web"})

    @app.get("/me")
    async def me(principal=Depends(auth.get_principal)):
        return {"kind": principal.kind}

    @app.get("/files")
    async def files(user_id: str = Depends(auth.require_user_id())):
        return {"user_id": user_id}

    client = TestClient(app)

    for path in ("/me", "/files"):
        response = client.get(
            path, headers={"Authorization": "Bearer token", "X-User-Id": "user-42"}
        )

        assert (response.status_code, response.json()["detail"]) == (
            401,
            "Untrusted identity",
        )


def test_authentication_error_is_normalized() -> None:
    app = FastAPI()
    auth = stub_authorizer(error=AuthenticationError("expired"))

    @app.get("/me")
    async def me(principal=Depends(auth.get_principal)):
        return {"subject": principal.subject}

    response = TestClient(app).get("/me", headers={"Authorization": "Bearer expired"})

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid bearer token"


def test_require_user_id_hands_the_route_the_user_a_service_acts_for() -> None:
    app = FastAPI()
    auth = stub_authorizer({"sub": "service-sub"})

    @app.get("/files")
    async def files(
        user_id: str = Depends(auth.require_user_id(Permission.LIBRARY_READ)),
    ):
        return {"user_id": user_id}

    client = TestClient(app)

    assert client.get(
        "/files", headers={"Authorization": "Bearer token", "X-User-Id": "user-42"}
    ).json() == {"user_id": "user-42"}

    # A service call that names no user cannot be scoped to one.
    response = client.get("/files", headers={"Authorization": "Bearer token"})

    assert (response.status_code, response.json()["detail"]) == (
        400,
        "X-User-Id header required",
    )

    # An empty header names nobody either.
    assert (
        client.get(
            "/files", headers={"Authorization": "Bearer token", "X-User-Id": " "}
        ).status_code
        == 400
    )


def test_require_user_id_refuses_a_principal_that_is_not_a_service() -> None:
    # Reachable only if a subclass swaps get_principal for one that lets other callers in; the user must still come from a service.
    class OtherAuthorizer(Authorizer):
        async def get_principal(self):  # pyright: ignore[reportIncompatibleMethodOverride]
            return BasePrincipal(kind="user", subject="zitadel-user-1")

    app = FastAPI()
    auth = OtherAuthorizer(StubVerifier().settings, StubVerifier())  # pyright: ignore[reportArgumentType]

    @app.get("/files")
    async def files(user_id: str = Depends(auth.require_user_id())):
        return {"user_id": user_id}

    response = TestClient(app).get("/files", headers={"X-User-Id": "user-42"})

    assert (response.status_code, response.json()["detail"]) == (
        403,
        "Service token required",
    )


def test_require_user_id_still_checks_the_permission() -> None:
    app = FastAPI()
    auth = stub_authorizer({"sub": "runtime-sub"})

    @app.get("/files")
    async def files(
        user_id: str = Depends(auth.require_user_id(Permission.LIBRARY_WRITE)),
    ):
        return {"user_id": user_id}

    response = TestClient(app).get(
        "/files", headers={"Authorization": "Bearer token", "X-User-Id": "user-42"}
    )

    assert response.status_code == 403
