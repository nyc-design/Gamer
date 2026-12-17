# gamer_shared/cache/pubsub.py

"""Redis pub/sub from the server's side, over the Upstash REST API: publishing a message, and asking how many subscribers a channel has.

A service cannot subscribe here, because a subscription needs a connection that stays open, and the REST API has none. The subscriber is some other program with a TCP connection to the same Upstash database.

Unlike the cache, nothing here is best-effort. A call that cannot reach Redis raises `PubSubUnavailableError`, because a caller that reads a failure as "no subscribers" would act on something that is not true.
"""

from __future__ import annotations

from gamer_shared.cache.redis_cache import create_redis_client
from gamer_shared.core.errors import GamerError
from gamer_shared.core.settings import SharedSettings


class PubSubUnavailableError(GamerError):
    """Redis could not be asked, because Upstash is not configured or the call failed."""


class RedisPubSub:
    """Publishes to Redis channels and counts their subscribers."""

    def __init__(self, settings: SharedSettings) -> None:
        self._client = create_redis_client(settings)

    async def _execute(self, command: list[str]) -> object:
        if self._client is None:
            raise PubSubUnavailableError("Upstash Redis is not configured")

        try:
            return await self._client.execute(command)

        # The client raises its own errors and those of its HTTP library, and every one of them means the same to a caller.
        except Exception as error:
            raise PubSubUnavailableError(
                f"Redis did not answer {command[0]}: {error}"
            ) from error

    async def publish(self, channel: str, message: str = "") -> int:
        """Publishes `message` on `channel`. Returns how many subscribers received it, where 0 means nobody was subscribed. Redis does not keep the message for a later subscriber."""

        delivered = await self._execute(["PUBLISH", channel, message])

        return int(str(delivered))

    async def subscriber_counts(self, channels: list[str]) -> dict[str, int]:
        """Returns how many subscribers each of `channels` has right now, by channel name. Asks Redis once for all of them, with `PUBSUB NUMSUB`. Only subscriptions to the exact channel name count, not pattern subscriptions."""

        if not channels:
            return {}

        answer = await self._execute(["PUBSUB", "NUMSUB", *channels])

        # The answer alternates channel names and counts: ["arcade:a1", 1, "arcade:a2", 0].
        if not isinstance(answer, list) or len(answer) != 2 * len(channels):
            raise PubSubUnavailableError(
                f"Redis gave an unexpected answer to PUBSUB NUMSUB: {answer!r}"
            )

        return {
            str(name): int(str(count))
            for name, count in zip(answer[0::2], answer[1::2], strict=True)
        }

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.close()
