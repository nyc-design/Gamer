"""Request and response models of the Saves API's Captures Route, one pair per endpoint.

Every class is a stub without fields. The Saves API's contracts task fills them in from the capability lines of each endpoint.
They are shared because another Gamer API calls this route. Only the Saves API's own agent or task edits this module.
"""

from pydantic import BaseModel

# GET /captures


class ListCapturesResponse(BaseModel):
    """What `list_captures` returns."""


# POST /captures


class CreateCaptureRequest(BaseModel):
    """What `create_capture` takes as its body."""


class CreateCaptureResponse(BaseModel):
    """What `create_capture` returns."""


# GET /captures/{capture_id}/resolve


class ResolveCaptureResponse(BaseModel):
    """What `resolve_capture` returns."""


# PATCH /captures/{capture_id}


class UpdateCaptureRequest(BaseModel):
    """What `update_capture` takes as its body."""


class UpdateCaptureResponse(BaseModel):
    """What `update_capture` returns."""
