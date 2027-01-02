"""Request and response models of the Client API's Sources Page Route, one pair per endpoint.

Every class is a stub without fields. The Client API's contracts task fills them in from the capability lines of each endpoint.
They stay in this service because no other Gamer API calls this route.
"""

from pydantic import BaseModel

# GET /sources


class ListSourcesResponse(BaseModel):
    """What `list_sources` returns."""


# POST /sources


class CreateSourceRequest(BaseModel):
    """What `create_source` takes as its body."""


class CreateSourceResponse(BaseModel):
    """What `create_source` returns."""


# PATCH /sources/{source_id}


class UpdateSourceRequest(BaseModel):
    """What `update_source` takes as its body."""


class UpdateSourceResponse(BaseModel):
    """What `update_source` returns."""


# POST /sources/{source_id}/refresh


class RefreshSourceResponse(BaseModel):
    """What `refresh_source` returns."""


# PUT /sources/{source_id}/enabled


class SetSourceEnabledRequest(BaseModel):
    """What `set_source_enabled` takes as its body."""


class SetSourceEnabledResponse(BaseModel):
    """What `set_source_enabled` returns."""
