"""Request and response models of the Credentials API's Credentials Route, one pair per endpoint.

Every class is a stub without fields. The Credentials API's contracts task fills them in from the capability lines of each endpoint.
They are shared because another Gamer API calls this route. Only the Credentials API's own agent or task edits this module.
"""

from pydantic import BaseModel

# GET /connections/{connection_id}/credentials


class ListConnectionCredentialsResponse(BaseModel):
    """What `list_connection_credentials` returns."""


# POST /connections/{connection_id}/auth-keys


class CreateConnectionAuthKeyRequest(BaseModel):
    """What `create_connection_auth_key` takes as its body."""


class CreateConnectionAuthKeyResponse(BaseModel):
    """What `create_connection_auth_key` returns."""
