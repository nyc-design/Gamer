"""Configurations Page Route of the Client API: Serves the Configurations Page, the Controller Mapping Modal, the Hotkey Profile Modal, the Hotkey Binding Modal and the Shader Preset Modal. Each page or modal has one endpoint that loads what it shows, and the others are its actions.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException

from app.models.contracts.configurations_page_contracts import (
    CreateControllerMappingRequest,
    CreateControllerMappingResponse,
    CreateHotkeyProfileBindingRequest,
    CreateHotkeyProfileBindingResponse,
    CreateHotkeyProfileRequest,
    CreateHotkeyProfileResponse,
    CreateShaderPresetRequest,
    CreateShaderPresetResponse,
    GetControllerMappingResponse,
    GetHotkeyProfileResponse,
    GetShaderPresetResponse,
    GetShaderResponse,
    ListControllerMappingEmulatorControlsResponse,
    ListControllerMappingEmulatorsResponse,
    ListControllerMappingsResponse,
    ListHotkeyActionsResponse,
    ListHotkeyProfilesResponse,
    ListShadersResponse,
    SetHotkeyProfileDefaultRequest,
    SetHotkeyProfileDefaultResponse,
    UpdateControllerMappingRequest,
    UpdateControllerMappingResponse,
    UpdateHotkeyProfileBindingRequest,
    UpdateHotkeyProfileBindingResponse,
    UpdateHotkeyProfileRequest,
    UpdateHotkeyProfileResponse,
    UpdateShaderPresetRequest,
    UpdateShaderPresetResponse,
)

router = APIRouter(prefix="/api", tags=["configurations-page-route"])


# STUB: list_hotkey_profiles
@router.get("/hotkey-profiles")
async def list_hotkey_profiles() -> ListHotkeyProfilesResponse:
    """Stub for `GET /hotkey-profiles`.

    Configurations Page: List hotkey profiles, each with its device, its number of bindings and whether it is the default
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_hotkey_actions
@router.get("/hotkey-actions")
async def list_hotkey_actions() -> ListHotkeyActionsResponse:
    """Stub for `GET /hotkey-actions`.

    Hotkey Binding Modal: List the actions a binding can use: Gamer's, the common emulator actions, and the specific actions of each emulator and tool
    Hotkey Binding Modal: Show which emulators support a common emulator action
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_hotkey_profile
@router.post("/hotkey-profiles")
async def create_hotkey_profile(
    body: CreateHotkeyProfileRequest,
) -> CreateHotkeyProfileResponse:
    """Stub for `POST /hotkey-profiles`.

    Configurations Page: Create a hotkey profile for a controller or a keyboard, which starts with Gamer's default bindings
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_hotkey_profile
@router.get("/hotkey-profiles/{profile_id}")
async def get_hotkey_profile(profile_id: str) -> GetHotkeyProfileResponse:
    """Stub for `GET /hotkey-profiles/{profile_id}`.

    Hotkey Profile Modal: Show a hotkey profile with its bindings in three groups: Gamer actions, common emulator actions, and actions of one emulator or tool
    Hotkey Profile Modal: Show how many emulators support each bound common action
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_hotkey_profile
@router.patch("/hotkey-profiles/{profile_id}")
async def update_hotkey_profile(
    profile_id: str, body: UpdateHotkeyProfileRequest
) -> UpdateHotkeyProfileResponse:
    """Stub for `PATCH /hotkey-profiles/{profile_id}`.

    Hotkey Profile Modal: Rename a hotkey profile
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_hotkey_profile
@router.delete("/hotkey-profiles/{profile_id}", status_code=204)
async def delete_hotkey_profile(profile_id: str) -> None:
    """Stub for `DELETE /hotkey-profiles/{profile_id}`.

    Hotkey Profile Modal: Delete a hotkey profile
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_hotkey_profile_binding
@router.post("/hotkey-profiles/bindings")
async def create_hotkey_profile_binding(
    body: CreateHotkeyProfileBindingRequest,
) -> CreateHotkeyProfileBindingResponse:
    """Stub for `POST /hotkey-profiles/bindings`.

    Hotkey Binding Modal: Bind a combination of controller buttons, or of a key with modifiers, to an action
    Hotkey Binding Modal: Reject a combination that another binding of the profile uses, and name that binding
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_hotkey_profile_binding
@router.patch("/hotkey-profiles/bindings/{binding_id}")
async def update_hotkey_profile_binding(
    binding_id: str, body: UpdateHotkeyProfileBindingRequest
) -> UpdateHotkeyProfileBindingResponse:
    """Stub for `PATCH /hotkey-profiles/bindings/{binding_id}`.

    Hotkey Binding Modal: Change the combination or the action of a binding
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_hotkey_profile_binding
@router.delete("/hotkey-profiles/bindings/{binding_id}", status_code=204)
async def delete_hotkey_profile_binding(binding_id: str) -> None:
    """Stub for `DELETE /hotkey-profiles/bindings/{binding_id}`.

    Hotkey Profile Modal: Remove a binding
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: set_hotkey_profile_default
@router.put("/hotkey-profiles/{profile_id}/default")
async def set_hotkey_profile_default(
    profile_id: str, body: SetHotkeyProfileDefaultRequest
) -> SetHotkeyProfileDefaultResponse:
    """Stub for `PUT /hotkey-profiles/{profile_id}/default`.

    Configurations Page: Make a hotkey profile the default for new sessions
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_shaders
@router.get("/shaders")
async def list_shaders() -> ListShadersResponse:
    """Stub for `GET /shaders`.

    Configurations Page: List the shaders Gamer ships, each with a short description
    Configurations Page: List the user's shader presets, each with the shader it is based on
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_shader_preset
@router.post("/shaders/presets")
async def create_shader_preset(
    body: CreateShaderPresetRequest,
) -> CreateShaderPresetResponse:
    """Stub for `POST /shaders/presets`.

    Shader Preset Modal: Create a shader preset from a shipped shader, with a name and the parameter values the user changed
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_shader_preset
@router.get("/shaders/presets/{preset_id}")
async def get_shader_preset(preset_id: str) -> GetShaderPresetResponse:
    """Stub for `GET /shaders/presets/{preset_id}`.

    Shader Preset Modal: Show a shader preset with its parameter values
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_shader_preset
@router.patch("/shaders/presets/{preset_id}")
async def update_shader_preset(
    preset_id: str, body: UpdateShaderPresetRequest
) -> UpdateShaderPresetResponse:
    """Stub for `PATCH /shaders/presets/{preset_id}`.

    Shader Preset Modal: Rename a shader preset or change its parameter values
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_shader_preset
@router.delete("/shaders/presets/{preset_id}", status_code=204)
async def delete_shader_preset(preset_id: str) -> None:
    """Stub for `DELETE /shaders/presets/{preset_id}`.

    Configurations Page: Delete a shader preset
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_shader
@router.get("/shaders/{shader_id}")
async def get_shader(shader_id: str) -> GetShaderResponse:
    """Stub for `GET /shaders/{shader_id}`.

    Shader Preset Modal: Show the parameters of a shipped shader, each with its range, step and default
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_controller_mappings
@router.get("/controller-mappings")
async def list_controller_mappings() -> ListControllerMappingsResponse:
    """Stub for `GET /controller-mappings`.

    Configurations Page: List the controller mappings of every emulator, each with its emulator and platform
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_controller_mapping
@router.post("/controller-mappings")
async def create_controller_mapping(
    body: CreateControllerMappingRequest,
) -> CreateControllerMappingResponse:
    """Stub for `POST /controller-mappings`.

    Controller Mapping Modal: Create a controller mapping for one emulator and platform
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_controller_mapping_emulators
@router.get("/controller-mappings/emulators")
async def list_controller_mapping_emulators() -> ListControllerMappingEmulatorsResponse:
    """Stub for `GET /controller-mappings/emulators`.

    Controller Mapping Modal: List the emulators and their platforms a mapping can be made for
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_controller_mapping_emulator_controls
@router.get("/controller-mappings/emulators/{emulator_id}/controls")
async def list_controller_mapping_emulator_controls(
    emulator_id: str,
) -> ListControllerMappingEmulatorControlsResponse:
    """Stub for `GET /controller-mappings/emulators/{emulator_id}/controls`.

    Controller Mapping Modal: List the controls of the chosen emulator and platform
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_controller_mapping
@router.get("/controller-mappings/{mapping_id}")
async def get_controller_mapping(mapping_id: str) -> GetControllerMappingResponse:
    """Stub for `GET /controller-mappings/{mapping_id}`.

    Controller Mapping Modal: Show controller mapping details
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_controller_mapping
@router.patch("/controller-mappings/{mapping_id}")
async def update_controller_mapping(
    mapping_id: str, body: UpdateControllerMappingRequest
) -> UpdateControllerMappingResponse:
    """Stub for `PATCH /controller-mappings/{mapping_id}`.

    Controller Mapping Modal: Modify controller mapping
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_controller_mapping
@router.delete("/controller-mappings/{mapping_id}", status_code=204)
async def delete_controller_mapping(mapping_id: str) -> None:
    """Stub for `DELETE /controller-mappings/{mapping_id}`.

    Configurations Page: Delete a controller mapping
    """
    raise HTTPException(status_code=501, detail="Not implemented")
