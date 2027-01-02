"""Arcades and the codes that enroll them.

Collections:
    arcades           Arcade
    enrollment_codes  EnrollmentCode
"""

from datetime import datetime

from pydantic import Field

from app.models.database.shared_models import HostArch, HostOS, MongoDocument


class Arcade(MongoDocument):
    """A machine of one user that runs the Arcade Agent and plays games. `id` is generated at enrollment.

    Whether the arcade is online is not stored. Redis is asked whether the agent is subscribed to the arcade's channel.

    Index: user_id. Unique: credential_sha256.
    """

    # Written by: enroll_agent
    # Read by: list_arcades, delete_arcade, create_session
    user_id: str = Field(
        description="The user who owns the arcade, taken from the enrollment code."
    )
    # Written by: enroll_agent
    # Read by: list_arcades, list_sessions, get_session
    name: str = Field(
        description="The name the user sees, which the agent sends at enrollment."
    )
    # Written by: enroll_agent
    # Read by: list_arcades, create_session, update_session
    os: HostOS = Field(
        description='The operating system the arcade\'s sessions run on, which packages are matched against. It is "linux" for an arcade that plays in the Gamer image, whatever the machine runs.'
    )
    # Written by: enroll_agent
    # Read by: list_arcades, create_session, update_session
    arch: HostArch = Field(description="The CPU the arcade's sessions run on.")
    # Written by: enroll_agent
    # Read by: list_arcades
    host_os: HostOS = Field(
        description="The operating system of the machine itself, where the agent runs. It is what the user is shown."
    )
    # Written by: enroll_agent
    # Read by: claim_agent_commands, create_agent_command_marker, finish_agent_command
    credential_sha256: str = Field(
        description="The SHA-256 of the credential that enrollment gave the agent, hex. The credential itself is not stored. It identifies the arcade on every later call of the agent."
    )
    # Written by: enroll_agent, claim_agent_commands
    # Read by: list_arcades
    agent_version: str | None = Field(
        default=None, description="The agent's version, as it last sent it."
    )
    # Written by: claim_agent_commands
    # Read by: list_arcades
    last_seen_at: datetime | None = Field(
        default=None,
        description="When the agent last asked for commands. None until it has asked once.",
    )
    # Written by: finish_agent_command
    # Read by: get_session
    local_address: str | None = Field(
        default=None,
        description="The arcade's address on its own network, which the boot command reports, for a player on that network.",
    )
    # Written by: create_agent_command_marker, finish_agent_command
    # Read by: get_session
    tailnet_name: str | None = Field(
        default=None,
        description="The arcade's name in the user's tailnet, which the network command reports.",
    )
    # Written by: create_agent_command_marker, finish_agent_command
    # Read by: get_session
    tailnet_addresses: list[str] = Field(
        default_factory=list,
        description="The arcade's addresses in the user's tailnet, for a player anywhere.",
    )
    # Written by: none
    # Read by: claim_agent_commands
    cache_budget_gb: int | None = Field(
        default=None,
        description="How many gigabytes of downloaded packages, games and firmware the arcade keeps for later sessions. None means the agent's own default.",
    )


class EnrollmentCode(MongoDocument):
    """A one-time code that turns a machine into one of a user's arcades. `id` is the code itself, such as "K7M2-9QXD".

    The user asks for a code in the web app and types it into the Arcade Agent, which sends it to the enroll endpoint.
    """

    # Written by: create_arcade_enrollment_code
    # Read by: enroll_agent
    user_id: str = Field(description="The user the new arcade will belong to.")
    # Written by: create_arcade_enrollment_code
    # Read by: enroll_agent
    expires_at: datetime = Field(description="The agent must enroll before this time.")
    # Written by: enroll_agent
    # Read by: enroll_agent
    used_at: datetime | None = Field(
        default=None,
        description="When an enrollment used the code. A code with a value here is refused.",
    )
