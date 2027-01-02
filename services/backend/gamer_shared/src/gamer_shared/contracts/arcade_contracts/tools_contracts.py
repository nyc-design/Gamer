"""Request and response models of the Arcade API's Tools Route, one pair per endpoint.

Every class is a stub without fields. The Arcade API's contracts task fills them in from the capability lines of each endpoint.
They are shared because another Gamer API calls this route. Only the Arcade API's own agent or task edits this module.
"""

from pydantic import BaseModel

# GET /tools


class ListToolsResponse(BaseModel):
    """What `list_tools` returns."""


# POST /tools


class CreateToolRequest(BaseModel):
    """What `create_tool` takes as its body."""


class CreateToolResponse(BaseModel):
    """What `create_tool` returns."""


# GET /tools/{tool_id}


class GetToolResponse(BaseModel):
    """What `get_tool` returns."""


# PATCH /tools/{tool_id}


class UpdateToolRequest(BaseModel):
    """What `update_tool` takes as its body."""


class UpdateToolResponse(BaseModel):
    """What `update_tool` returns."""


# POST /tools/releases


class CreateToolReleaseRequest(BaseModel):
    """What `create_tool_release` takes as its body."""


class CreateToolReleaseResponse(BaseModel):
    """What `create_tool_release` returns."""


# GET /tools/releases/{release_id}


class GetToolReleaseResponse(BaseModel):
    """What `get_tool_release` returns."""


# PATCH /tools/releases/{release_id}


class UpdateToolReleaseRequest(BaseModel):
    """What `update_tool_release` takes as its body."""


class UpdateToolReleaseResponse(BaseModel):
    """What `update_tool_release` returns."""


# POST /tools/packages


class CreateToolPackageRequest(BaseModel):
    """What `create_tool_package` takes as its body."""


class CreateToolPackageResponse(BaseModel):
    """What `create_tool_package` returns."""


# POST /tools/actions


class CreateToolActionRequest(BaseModel):
    """What `create_tool_action` takes as its body."""


class CreateToolActionResponse(BaseModel):
    """What `create_tool_action` returns."""


# PATCH /tools/actions/{action_id}


class UpdateToolActionRequest(BaseModel):
    """What `update_tool_action` takes as its body."""


class UpdateToolActionResponse(BaseModel):
    """What `update_tool_action` returns."""


# POST /tools/options


class CreateToolOptionRequest(BaseModel):
    """What `create_tool_option` takes as its body."""


class CreateToolOptionResponse(BaseModel):
    """What `create_tool_option` returns."""


# PATCH /tools/options/{option_id}


class UpdateToolOptionRequest(BaseModel):
    """What `update_tool_option` takes as its body."""


class UpdateToolOptionResponse(BaseModel):
    """What `update_tool_option` returns."""
