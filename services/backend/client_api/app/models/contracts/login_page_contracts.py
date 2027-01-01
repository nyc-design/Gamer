"""Request and response models of the Client API's Login Page Route, one pair per endpoint.

Every class is a stub without fields. The Client API's contracts task fills them in from the capability lines of each endpoint.
They stay in this service because no other Gamer API calls this route.
"""

from pydantic import BaseModel

# GET /auth/session


class GetAuthSessionResponse(BaseModel):
    """What `get_auth_session` returns."""


# GET /auth/login


class StartAuthLoginResponse(BaseModel):
    """What `start_auth_login` returns."""


# GET /auth/callback


class CompleteAuthLoginResponse(BaseModel):
    """What `complete_auth_login` returns."""


# POST /auth/logout


class LogoutResponse(BaseModel):
    """What `logout` returns."""
