# arcade_api/app/services/arcades/arcade_nudge.py

"""The Redis nudge that tells an Arcade Agent to ask for work now. The command queue in MongoDB stays the source of truth (docs/arcade-architecture.md, Command loop)."""


# STUB: publish_nudge
async def publish_nudge(arcade_id: str) -> None:
    """Publishes a nudge on an arcade's Redis channel, so its agent calls the claim endpoint now. The nudge carries no command. Returns nothing.

    `arcade_id` names the arcade whose channel gets the nudge. A nudge that no agent receives changes nothing: the commands stay in the queue, the agent asks for them when it next connects to Redis, and a command with a claim deadline expires if that takes too long.
    """

    raise NotImplementedError
