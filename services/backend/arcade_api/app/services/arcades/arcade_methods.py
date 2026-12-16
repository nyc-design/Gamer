# arcade_api/app/services/arcades/arcade_methods.py

"""Whether an arcade is online. Nothing stores this, and the Arcade Agent does not report it. The agent keeps one Redis connection subscribed to its arcade's channel, and Redis is asked how many subscribers that channel has (docs/arcade-architecture.md, When an arcade is online).

The Redis nudge that tells an Arcade Agent to ask for work now. The command queue in MongoDB stays the source of truth (docs/arcade-architecture.md, Command loop).
"""

from app.core.runtime import runtime


def arcade_channel(arcade_id: str) -> str:
    """Returns the name of the Redis channel that an arcade's agent subscribes to, e.g. "arcade:a1"."""

    return f"arcade:{arcade_id}"


# IMPLEMENTED: find_online_arcades
async def find_online_arcades(arcade_ids: list[str]) -> set[str]:
    """Returns the IDs of the arcades whose agent is subscribed to its Redis channel right now, which are the arcades a nudge would reach. It asks Redis once for all of them, with `PUBSUB NUMSUB` and one channel per arcade.

    `arcade_ids` are the arcades to ask about. An arcade that is missing from the result has no subscriber. That is also true for a short time after its machine lost power or its network, until Redis notices the dead connection, which is why a released command has a claim deadline as well.

    Raises `gamer_shared`'s `PubSubUnavailableError` when Redis cannot be asked, so a caller never reads a Redis outage as every arcade being offline.
    """

    # Return an empty set without asking Redis when `arcade_ids` is empty.
    if not arcade_ids:
        return set()

    # Ask Redis once for the subscriber count of every arcade's channel, through `runtime.pubsub`, which sends one `PUBSUB NUMSUB` command over the Upstash REST API. It raises `PubSubUnavailableError` when the command fails, and that error is left to rise.
    counts = await runtime.pubsub.subscriber_counts(
        [arcade_channel(arcade_id) for arcade_id in arcade_ids]
    )

    # Return the ID of every arcade whose channel has at least one subscriber.
    return {
        arcade_id
        for arcade_id in arcade_ids
        if counts.get(arcade_channel(arcade_id), 0) > 0
    }


# IMPLEMENTED: publish_nudge
async def publish_nudge(arcade_id: str) -> None:
    """Publishes a nudge on an arcade's Redis channel, so its agent calls the claim endpoint now. The nudge carries no command. Returns nothing.

    `arcade_id` names the arcade whose channel gets the nudge. A nudge that no agent receives changes nothing: the commands stay in the queue, the agent asks for them when it next connects to Redis, and a command with a claim deadline expires if that takes too long.
    """

    # Publish an empty message on the arcade's channel through `runtime.pubsub`, the same client that `find_online_arcades` uses. The client's `PubSubUnavailableError` is left to rise when Redis cannot be reached. A caller that has just queued commands decides what that means: `start_session` fails the session, because nothing would tell the agent to claim the boot command before its claim deadline.
    await runtime.pubsub.publish(arcade_channel(arcade_id))
