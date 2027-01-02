"""Request and response models of the Arcade API's Hotkey Profiles Route, one pair per endpoint.

Every class is a stub without fields. The Arcade API's contracts task fills them in from the capability lines of each endpoint.
They are shared because another Gamer API calls this route. Only the Arcade API's own agent or task edits this module.
"""

from pydantic import BaseModel

# GET /hotkey-profiles


class ListHotkeyProfilesResponse(BaseModel):
    """What `list_hotkey_profiles` returns."""


# POST /hotkey-profiles


class CreateHotkeyProfileRequest(BaseModel):
    """What `create_hotkey_profile` takes as its body."""


class CreateHotkeyProfileResponse(BaseModel):
    """What `create_hotkey_profile` returns."""


# GET /hotkey-profiles/actions


class ListHotkeyProfileActionsResponse(BaseModel):
    """What `list_hotkey_profile_actions` returns."""


# POST /hotkey-profiles/bindings


class CreateHotkeyProfileBindingRequest(BaseModel):
    """What `create_hotkey_profile_binding` takes as its body."""


class CreateHotkeyProfileBindingResponse(BaseModel):
    """What `create_hotkey_profile_binding` returns."""


# PATCH /hotkey-profiles/bindings/{binding_id}


class UpdateHotkeyProfileBindingRequest(BaseModel):
    """What `update_hotkey_profile_binding` takes as its body."""


class UpdateHotkeyProfileBindingResponse(BaseModel):
    """What `update_hotkey_profile_binding` returns."""


# GET /hotkey-profiles/{profile_id}


class GetHotkeyProfileResponse(BaseModel):
    """What `get_hotkey_profile` returns."""


# PATCH /hotkey-profiles/{profile_id}


class UpdateHotkeyProfileRequest(BaseModel):
    """What `update_hotkey_profile` takes as its body."""


class UpdateHotkeyProfileResponse(BaseModel):
    """What `update_hotkey_profile` returns."""
