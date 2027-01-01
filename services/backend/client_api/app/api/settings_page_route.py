"""Settings Page Route of the Client API: Serves the Settings Page: the first endpoint loads what it shows, and the others are its actions.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException

from app.models.contracts.settings_page_contracts import (
    CompleteSettingsProviderLoginRequest,
    CompleteSettingsProviderLoginResponse,
    GetSettingsProviderLoginResponse,
    GetSettingsResponse,
    LogoutSettingsProviderResponse,
    StartSettingsProviderLoginRequest,
    StartSettingsProviderLoginResponse,
    UpdateSettingsRequest,
    UpdateSettingsResponse,
)

router = APIRouter(prefix="/api", tags=["settings-page-route"])


# STUB: get_settings
@router.get("/settings")
async def get_settings() -> GetSettingsResponse:
    """Stub for `GET /settings`.

    Settings Page: List settings for user
    Settings Page: Show list of connected / not connected providers
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_settings
@router.patch("/settings")
async def update_settings(body: UpdateSettingsRequest) -> UpdateSettingsResponse:
    """Stub for `PATCH /settings`.

    Settings Page: Set settings (including defaults for providers)
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: start_settings_provider_login
@router.post("/settings/providers/{provider_id}/login")
async def start_settings_provider_login(
    provider_id: str, body: StartSettingsProviderLoginRequest
) -> StartSettingsProviderLoginResponse:
    """Stub for `POST /settings/providers/{provider_id}/login`.

    Settings Page: Login to providers
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_settings_provider_login
@router.get("/settings/providers/{provider_id}/login")
async def get_settings_provider_login(
    provider_id: str,
) -> GetSettingsProviderLoginResponse:
    """Stub for `GET /settings/providers/{provider_id}/login`.

    Settings Page: Show login status while a provider waits for approval
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: complete_settings_provider_login
@router.post("/settings/providers/{provider_id}/login/complete")
async def complete_settings_provider_login(
    provider_id: str, body: CompleteSettingsProviderLoginRequest
) -> CompleteSettingsProviderLoginResponse:
    """Stub for `POST /settings/providers/{provider_id}/login/complete`.

    Settings Page: Finish a login after the provider sends the user back to the web app
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: logout_settings_provider
@router.post("/settings/providers/{provider_id}/logout")
async def logout_settings_provider(provider_id: str) -> LogoutSettingsProviderResponse:
    """Stub for `POST /settings/providers/{provider_id}/logout`.

    Settings Page: Logout
    """
    raise HTTPException(status_code=501, detail="Not implemented")
