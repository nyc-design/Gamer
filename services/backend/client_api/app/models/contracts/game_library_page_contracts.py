"""Request and response models of the Client API's Game Library Page Route, one pair per endpoint.

Every class is a stub without fields. The Client API's contracts task fills them in from the capability lines of each endpoint.
They stay in this service because no other Gamer API calls this route.
"""

from pydantic import BaseModel

# GET /library


class GetLibraryResponse(BaseModel):
    """What `get_library` returns."""
