"""Request and response models of the Arcade API's Sessions Route, one pair per endpoint.

Every class is a stub without fields. The Arcade API's contracts task fills them in from the capability lines of each endpoint.
They are shared because another Gamer API calls this route. Only the Arcade API's own agent or task edits this module.
"""

from pydantic import BaseModel

# POST /sessions


class CreateSessionRequest(BaseModel):
    """What `create_session` takes as its body."""


class CreateSessionResponse(BaseModel):
    """What `create_session` returns."""


# GET /sessions


class ListSessionsResponse(BaseModel):
    """What `list_sessions` returns."""


# GET /sessions/{session_id}


class GetSessionResponse(BaseModel):
    """What `get_session` returns."""


# POST /sessions/{session_id}/stop


class StopSessionResponse(BaseModel):
    """What `stop_session` returns."""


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


# GET /sessions/{session_id}/actions


class ListSessionActionsResponse(BaseModel):
    """What `list_session_actions` returns."""
