"""Request and response models of the Credentials API's Connections Route, one pair per endpoint.

Every class is a stub without fields. The Credentials API's contracts task fills them in from the capability lines of each endpoint.
They are shared because another Gamer API calls this route. Only the Credentials API's own agent or task edits this module.
"""

from pydantic import BaseModel

# GET /providers


class ListProvidersResponse(BaseModel):
    """What `list_providers` returns."""


# GET /connections


class ListConnectionsResponse(BaseModel):
    """What `list_connections` returns."""


# POST /connections


class CreateConnectionRequest(BaseModel):
    """What `create_connection` takes as its body."""


class CreateConnectionResponse(BaseModel):
    """What `create_connection` returns."""


# GET /connections/{connection_id}


class GetConnectionResponse(BaseModel):
    """What `get_connection` returns."""


# POST /connections/{connection_id}/complete


class CompleteConnectionRequest(BaseModel):
    """What `complete_connection` takes as its body."""


class CompleteConnectionResponse(BaseModel):
    """What `complete_connection` returns."""
