"""Request and response models of the Arcade API's Shaders Route, one pair per endpoint.

Every class is a stub without fields. The Arcade API's contracts task fills them in from the capability lines of each endpoint.
They are shared because another Gamer API calls this route. Only the Arcade API's own agent or task edits this module.
"""

from pydantic import BaseModel

# GET /shaders


class ListShadersResponse(BaseModel):
    """What `list_shaders` returns."""


# GET /shaders/presets


class ListShaderPresetsResponse(BaseModel):
    """What `list_shader_presets` returns."""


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
