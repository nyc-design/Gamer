# arcade_api/app/services/arcades/arcade_status.py

"""Whether an arcade is online. Nothing stores this, and the Arcade Agent does not report it. The agent keeps one Redis connection subscribed to its arcade's channel, and Redis is asked how many subscribers that channel has (docs/arcade-architecture.md, When an arcade is online)."""


class RedisUnavailableError(Exception):
    """Redis could not be asked which arcades have a subscriber."""


# STUB: find_online_arcades
async def find_online_arcades(arcade_ids: list[str]) -> set[str]:
    """Returns the IDs of the arcades whose agent is subscribed to its Redis channel right now, which are the arcades a nudge would reach. It asks Redis once for all of them, with `PUBSUB NUMSUB` and one channel per arcade.

    `arcade_ids` are the arcades to ask about. An arcade that is missing from the result has no subscriber. That is also true for a short time after its machine lost power or its network, until Redis notices the dead connection, which is why a released command has a claim deadline as well.

    Raises `RedisUnavailableError` when Redis cannot be asked, so a caller never reads a Redis outage as every arcade being offline.
    """

    # Return an empty set without asking Redis when `arcade_ids` is empty.

    # Send one `PUBSUB NUMSUB` command to Redis with the channel `arcade:<arcade_id>` of every arcade, through the Redis client of the runtime. That client does not exist yet: the shared cache speaks to Upstash over REST and has no pub/sub call.

    # Raise `RedisUnavailableError` from the client's error when the command fails or times out.

    # Read the answer, which alternates channel names and subscriber counts, and return the ID of every arcade whose channel has at least one subscriber.

    raise NotImplementedError
