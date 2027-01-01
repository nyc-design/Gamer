"""Request and response models of the Client API's Session Management Page Route, one pair per endpoint.

Every class is a stub without fields. The Client API's contracts task fills them in from the capability lines of each endpoint.
They stay in this service because no other Gamer API calls this route.
"""

from pydantic import BaseModel

# GET /sessions/{session_id}


class GetSessionResponse(BaseModel):
    """What `get_session` returns."""


# GET /sessions/{session_id}/choices


class GetSessionChoicesResponse(BaseModel):
    """What `get_session_choices` returns."""


# GET /sessions/{session_id}/games


class ListSessionGamesResponse(BaseModel):
    """What `list_session_games` returns."""


# PATCH /sessions/{session_id}


class UpdateSessionRequest(BaseModel):
    """What `update_session` takes as its body."""


class UpdateSessionResponse(BaseModel):
    """What `update_session` returns."""


# POST /sessions/{session_id}/actions


class CreateSessionActionRequest(BaseModel):
    """What `create_session_action` takes as its body."""


class CreateSessionActionResponse(BaseModel):
    """What `create_session_action` returns."""


# POST /sessions/{session_id}/stop


class StopSessionResponse(BaseModel):
    """What `stop_session` returns."""
