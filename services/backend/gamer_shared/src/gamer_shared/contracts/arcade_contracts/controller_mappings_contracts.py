"""Request and response models of the Arcade API's Controller Mappings Route, one pair per endpoint.

Every class is a stub without fields. The Arcade API's contracts task fills them in from the capability lines of each endpoint.
They are shared because another Gamer API calls this route. Only the Arcade API's own agent or task edits this module.
"""

from pydantic import BaseModel

# GET /controller-mappings


class ListControllerMappingsResponse(BaseModel):
    """What `list_controller_mappings` returns."""


# POST /controller-mappings


class CreateControllerMappingRequest(BaseModel):
    """What `create_controller_mapping` takes as its body."""


class CreateControllerMappingResponse(BaseModel):
    """What `create_controller_mapping` returns."""


# GET /controller-mappings/controls


class ListControllerMappingControlsResponse(BaseModel):
    """What `list_controller_mapping_controls` returns."""


# GET /controller-mappings/{mapping_id}


class GetControllerMappingResponse(BaseModel):
    """What `get_controller_mapping` returns."""


# PATCH /controller-mappings/{mapping_id}


class UpdateControllerMappingRequest(BaseModel):
    """What `update_controller_mapping` takes as its body."""


class UpdateControllerMappingResponse(BaseModel):
    """What `update_controller_mapping` returns."""
