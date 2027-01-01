"""Request and response models of the Games API's Sources Route, one pair per endpoint.

Every class is a stub without fields. The Games API's contracts task fills them in from the capability lines of each endpoint.
They are shared because another Gamer API calls this route. Only the Games API's own agent or task edits this module.
"""

from pydantic import BaseModel

# POST /sources


class CreateSourceRequest(BaseModel):
    """What `create_source` takes as its body."""


class CreateSourceResponse(BaseModel):
    """What `create_source` returns."""


# GET /sources


class ListSourcesResponse(BaseModel):
    """What `list_sources` returns."""


# GET /sources/entries


class ListSourceEntriesResponse(BaseModel):
    """What `list_source_entries` returns."""


# PATCH /sources/entries/{entry_id}


class UpdateSourceEntryRequest(BaseModel):
    """What `update_source_entry` takes as its body."""


class UpdateSourceEntryResponse(BaseModel):
    """What `update_source_entry` returns."""


# PATCH /sources/{source_id}


class UpdateSourceRequest(BaseModel):
    """What `update_source` takes as its body."""


class UpdateSourceResponse(BaseModel):
    """What `update_source` returns."""


# POST /sources/{source_id}/refresh


class RefreshSourceResponse(BaseModel):
    """What `refresh_source` returns."""
