# arcade_api/app/services/arcades/arcade_nudge.py

"""The Redis nudge that tells an Arcade Agent to ask for work now. The command queue in MongoDB stays the source of truth (docs/arcade-architecture.md, Command loop)."""

from app.core.runtime import runtime
from app.services.arcades.arcade_status import arcade_channel


# IMPLEMENTED: publish_nudge
async def publish_nudge(arcade_id: str) -> None:
    """Publishes a nudge on an arcade's Redis channel, so its agent calls the claim endpoint now. The nudge carries no command. Returns nothing.

    `arcade_id` names the arcade whose channel gets the nudge. A nudge that no agent receives changes nothing: the commands stay in the queue, the agent asks for them when it next connects to Redis, and a command with a claim deadline expires if that takes too long.
    """

    # Publish an empty message on the arcade's channel through `runtime.pubsub`, the same client that `find_online_arcades` uses. The client's `PubSubUnavailableError` is left to rise when Redis cannot be reached. A caller that has just queued commands decides what that means: `start_session` fails the session, because nothing would tell the agent to claim the boot command before its claim deadline.
    await runtime.pubsub.publish(arcade_channel(arcade_id))
