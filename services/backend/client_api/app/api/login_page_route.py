"""Login Page Route of the Client API: Serves the Login Page and the Settings Page. Each page or modal has one endpoint that loads what it shows, and the others are its actions.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException

from app.models.contracts.login_page_contracts import (
    CompleteAuthLoginResponse,
    GetAuthSessionResponse,
    LogoutResponse,
    StartAuthLoginResponse,
)

router = APIRouter(prefix="/api", tags=["login-page-route"])


# STUB: get_auth_session
@router.get("/auth/session")
async def get_auth_session() -> GetAuthSessionResponse:
    """Stub for `GET /auth/session`.

    Login Page: Show whether a user is signed in when the web app opens, so a signed-out user gets the Login Page
    Settings Page: Show the email of the signed-in account
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: start_auth_login
@router.get("/auth/login")
async def start_auth_login() -> StartAuthLoginResponse:
    """Stub for `GET /auth/login`.

    Login Page: Start a sign-in at ZITADEL and send the browser to its sign-in page
    Login Page: Start account creation at ZITADEL and send the browser to its registration page
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: complete_auth_login
@router.get("/auth/callback")
async def complete_auth_login() -> CompleteAuthLoginResponse:
    """Stub for `GET /auth/callback`.

    Login Page: Finish the sign-in when ZITADEL sends the user back, and open the Library tab
    Login Page: Create the Gamer user with default settings the first time an account signs in
    Login Page: Show that a sign-in failed or was cancelled, with a way to try again
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: logout
@router.post("/auth/logout")
async def logout() -> LogoutResponse:
    """Stub for `POST /auth/logout`.

    Settings Page: Sign out of Gamer in this browser, and show the Login Page
    """
    raise HTTPException(status_code=501, detail="Not implemented")
