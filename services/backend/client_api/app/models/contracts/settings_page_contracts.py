"""Request and response models of the Client API's Settings Page Route, one pair per endpoint.

Every class is a stub without fields. The Client API's contracts task fills them in from the capability lines of each endpoint.
They stay in this service because no other Gamer API calls this route.
"""

from pydantic import BaseModel

# GET /settings


class GetSettingsResponse(BaseModel):
    """What `get_settings` returns."""


# PATCH /settings


class UpdateSettingsRequest(BaseModel):
    """What `update_settings` takes as its body."""


class UpdateSettingsResponse(BaseModel):
    """What `update_settings` returns."""


# POST /settings/providers/{provider_id}/login


class StartSettingsProviderLoginRequest(BaseModel):
    """What `start_settings_provider_login` takes as its body."""


class StartSettingsProviderLoginResponse(BaseModel):
    """What `start_settings_provider_login` returns."""


# GET /settings/providers/{provider_id}/login


class GetSettingsProviderLoginResponse(BaseModel):
    """What `get_settings_provider_login` returns."""


# POST /settings/providers/{provider_id}/login/complete


class CompleteSettingsProviderLoginRequest(BaseModel):
    """What `complete_settings_provider_login` takes as its body."""


class CompleteSettingsProviderLoginResponse(BaseModel):
    """What `complete_settings_provider_login` returns."""


# POST /settings/providers/{provider_id}/logout


class LogoutSettingsProviderResponse(BaseModel):
    """What `logout_settings_provider` returns."""
