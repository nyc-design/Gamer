"""Request and response models of the Client API's Play Page Route, one pair per endpoint.

Every class is a stub without fields. The Client API's contracts task fills them in from the capability lines of each endpoint.
They stay in this service because no other Gamer API calls this route.
"""

from pydantic import BaseModel

# GET /sessions


class ListSessionsResponse(BaseModel):
    """What `list_sessions` returns."""


# GET /arcades


class ListArcadesResponse(BaseModel):
    """What `list_arcades` returns."""


# POST /arcades/enrollment-codes


class CreateArcadeEnrollmentCodeRequest(BaseModel):
    """What `create_arcade_enrollment_code` takes as its body."""


class CreateArcadeEnrollmentCodeResponse(BaseModel):
    """What `create_arcade_enrollment_code` returns."""
