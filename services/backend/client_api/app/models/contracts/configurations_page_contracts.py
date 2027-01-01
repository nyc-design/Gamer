"""Request and response models of the Client API's Configurations Page Route, one pair per endpoint.

Every class is a stub without fields. The Client API's contracts task fills them in from the capability lines of each endpoint.
They stay in this service because no other Gamer API calls this route.
"""

from pydantic import BaseModel

# GET /hotkey-profiles


class ListHotkeyProfilesResponse(BaseModel):
    """What `list_hotkey_profiles` returns."""


# GET /hotkey-actions


class ListHotkeyActionsResponse(BaseModel):
    """What `list_hotkey_actions` returns."""


# POST /hotkey-profiles


class CreateHotkeyProfileRequest(BaseModel):
    """What `create_hotkey_profile` takes as its body."""


class CreateHotkeyProfileResponse(BaseModel):
    """What `create_hotkey_profile` returns."""


# GET /hotkey-profiles/{profile_id}


class GetHotkeyProfileResponse(BaseModel):
    """What `get_hotkey_profile` returns."""


# PATCH /hotkey-profiles/{profile_id}


class UpdateHotkeyProfileRequest(BaseModel):
    """What `update_hotkey_profile` takes as its body."""


class UpdateHotkeyProfileResponse(BaseModel):
    """What `update_hotkey_profile` returns."""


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


# PUT /hotkey-profiles/{profile_id}/default


class SetHotkeyProfileDefaultRequest(BaseModel):
    """What `set_hotkey_profile_default` takes as its body."""


class SetHotkeyProfileDefaultResponse(BaseModel):
    """What `set_hotkey_profile_default` returns."""


# GET /shaders


class ListShadersResponse(BaseModel):
    """What `list_shaders` returns."""


# POST /shaders/presets


class CreateShaderPresetRequest(BaseModel):
    """What `create_shader_preset` takes as its body."""


class CreateShaderPresetResponse(BaseModel):
    """What `create_shader_preset` returns."""


# GET /shaders/presets/{preset_id}


class GetShaderPresetResponse(BaseModel):
    """What `get_shader_preset` returns."""


# PATCH /shaders/presets/{preset_id}


class UpdateShaderPresetRequest(BaseModel):
    """What `update_shader_preset` takes as its body."""


class UpdateShaderPresetResponse(BaseModel):
    """What `update_shader_preset` returns."""


# GET /shaders/{shader_id}


class GetShaderResponse(BaseModel):
    """What `get_shader` returns."""


# GET /controller-mappings


class ListControllerMappingsResponse(BaseModel):
    """What `list_controller_mappings` returns."""


# POST /controller-mappings


class CreateControllerMappingRequest(BaseModel):
    """What `create_controller_mapping` takes as its body."""


class CreateControllerMappingResponse(BaseModel):
    """What `create_controller_mapping` returns."""


# GET /controller-mappings/emulators


class ListControllerMappingEmulatorsResponse(BaseModel):
    """What `list_controller_mapping_emulators` returns."""


# GET /controller-mappings/emulators/{emulator_id}/controls


class ListControllerMappingEmulatorControlsResponse(BaseModel):
    """What `list_controller_mapping_emulator_controls` returns."""


# GET /controller-mappings/{mapping_id}


class GetControllerMappingResponse(BaseModel):
    """What `get_controller_mapping` returns."""


# PATCH /controller-mappings/{mapping_id}


class UpdateControllerMappingRequest(BaseModel):
    """What `update_controller_mapping` takes as its body."""


class UpdateControllerMappingResponse(BaseModel):
    """What `update_controller_mapping` returns."""
