"""Request and response models of the Games API's Assets Route, one pair per endpoint.

Every class is a stub without fields. The Games API's contracts task fills them in from the capability lines of each endpoint.
They are shared because another Gamer API calls this route. Only the Games API's own agent or task edits this module.
"""

from pydantic import BaseModel

# GET /assets


class ListAssetsResponse(BaseModel):
    """What `list_assets` returns."""


# POST /assets


class CreateAssetRequest(BaseModel):
    """What `create_asset` takes as its body."""


class CreateAssetResponse(BaseModel):
    """What `create_asset` returns."""
