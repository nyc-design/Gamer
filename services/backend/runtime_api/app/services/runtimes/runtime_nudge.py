# runtime_api/app/services/runtimes/runtime_nudge.py

"""The Redis nudge that tells a Runtime Agent to ask for work now. The command queue in MongoDB stays the source of truth (docs/runtime-architecture.md, Command loop)."""


# STUB: publish_nudge
async def publish_nudge(runtime_id: str) -> None:
    """Publishes a nudge on a runtime's Redis channel, so its agent calls the claim endpoint now instead of at its next 60-second check. The nudge carries no command. Returns nothing.

    `runtime_id` names the runtime whose channel gets the nudge. A nudge that no agent receives changes nothing, because the commands stay in the queue until the agent asks.
    """

    raise NotImplementedError
