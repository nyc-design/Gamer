"""Shaders Route of the Arcade API: The shaders Gamer ships and the user's shader presets, which are shipped shaders with the user's parameter values.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.contracts.arcade_contracts.shaders_contracts import (
    CreateShaderPresetRequest,
    CreateShaderPresetResponse,
    GetShaderPresetResponse,
    GetShaderResponse,
    ListShaderPresetsResponse,
    ListShadersResponse,
    UpdateShaderPresetRequest,
    UpdateShaderPresetResponse,
)

router = APIRouter(prefix="/api", tags=["shaders-route"])


# STUB: list_shaders
@router.get("/shaders")
async def list_shaders() -> ListShadersResponse:
    """Stub for `GET /shaders`.

    Client API: List the shaders Gamer ships, which are tested on the Gamer image, each with a short description
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_shader_presets
@router.get("/shaders/presets")
async def list_shader_presets() -> ListShaderPresetsResponse:
    """Stub for `GET /shaders/presets`.

    Client API: List the user's shader presets
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_shader_preset
@router.post("/shaders/presets")
async def create_shader_preset(
    body: CreateShaderPresetRequest,
) -> CreateShaderPresetResponse:
    """Stub for `POST /shaders/presets`.

    Client API: Create a shader preset from the shipped shader named in the request, with the parameter values the user changed
    Client API: Reject a shader preset with a parameter the shader does not have or a value outside the parameter's range
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_shader_preset
@router.get("/shaders/presets/{preset_id}")
async def get_shader_preset(preset_id: str) -> GetShaderPresetResponse:
    """Stub for `GET /shaders/presets/{preset_id}`.

    Client API: Show shader preset details
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_shader_preset
@router.patch("/shaders/presets/{preset_id}")
async def update_shader_preset(
    preset_id: str, body: UpdateShaderPresetRequest
) -> UpdateShaderPresetResponse:
    """Stub for `PATCH /shaders/presets/{preset_id}`.

    Client API: Modify shader preset
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_shader_preset
@router.delete("/shaders/presets/{preset_id}", status_code=204)
async def delete_shader_preset(preset_id: str) -> None:
    """Stub for `DELETE /shaders/presets/{preset_id}`.

    Client API: Delete shader preset
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_shader
@router.get("/shaders/{shader_id}")
async def get_shader(shader_id: str) -> GetShaderResponse:
    """Stub for `GET /shaders/{shader_id}`.

    Client API: Show the parameters of a shipped shader, each with its range, step and default
    """
    raise HTTPException(status_code=501, detail="Not implemented")
