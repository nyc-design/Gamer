"""Request and response models of the Client API's Session Builder Page Route, one pair per endpoint.

Every class is a stub without fields. The Client API's contracts task fills them in from the capability lines of each endpoint.
They stay in this service because no other Gamer API calls this route.
"""

from pydantic import BaseModel

# GET /session-builder


class GetSessionBuilderResponse(BaseModel):
    """What `get_session_builder` returns."""


# GET /session-builder/games


class ListSessionBuilderGamesResponse(BaseModel):
    """What `list_session_builder_games` returns."""


# GET /session-builder/choices


class GetSessionBuilderChoicesResponse(BaseModel):
    """What `get_session_builder_choices` returns."""


# POST /session-builder/start


class StartSessionRequest(BaseModel):
    """What `start_session` takes as its body."""


class StartSessionResponse(BaseModel):
    """What `start_session` returns."""
