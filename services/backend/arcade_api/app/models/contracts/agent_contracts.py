"""Request and response models of the Arcade API's Agent Route, one pair per endpoint.

Every class is a stub without fields. The Arcade API's contracts task fills them in from the capability lines of each endpoint.
They stay in this service because no other Gamer API calls this route.
"""

from pydantic import BaseModel

# POST /agent/enroll


class EnrollAgentRequest(BaseModel):
    """What `enroll_agent` takes as its body."""


class EnrollAgentResponse(BaseModel):
    """What `enroll_agent` returns."""


# POST /agent/commands/claim


class ClaimAgentCommandsRequest(BaseModel):
    """What `claim_agent_commands` takes as its body."""


class ClaimAgentCommandsResponse(BaseModel):
    """What `claim_agent_commands` returns."""


# POST /agent/commands/{command_id}/markers


class CreateAgentCommandMarkerRequest(BaseModel):
    """What `create_agent_command_marker` takes as its body."""


class CreateAgentCommandMarkerResponse(BaseModel):
    """What `create_agent_command_marker` returns."""


# POST /agent/commands/{command_id}/finished


class FinishAgentCommandRequest(BaseModel):
    """What `finish_agent_command` takes as its body."""


class FinishAgentCommandResponse(BaseModel):
    """What `finish_agent_command` returns."""
