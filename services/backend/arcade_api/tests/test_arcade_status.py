"""`find_online_arcades` and `publish_nudge`, with the runtime's Redis pub/sub replaced."""

import pytest

from app.services.arcades import arcade_nudge, arcade_status
from app.services.arcades.arcade_nudge import publish_nudge
from app.services.arcades.arcade_status import find_online_arcades


class FakePubSub:
    def __init__(self, counts: dict[str, int]) -> None:
        self.counts = counts
        self.asked: list[list[str]] = []
        self.published: list[str] = []

    async def subscriber_counts(self, channels: list[str]) -> dict[str, int]:
        self.asked.append(channels)

        return {channel: self.counts.get(channel, 0) for channel in channels}

    async def publish(self, channel: str, message: str = "") -> int:
        self.published.append(channel)

        return self.counts.get(channel, 0)


class FakeRuntime:
    def __init__(self, counts: dict[str, int]) -> None:
        self.pubsub = FakePubSub(counts)


async def test_an_arcade_with_a_subscribed_agent_is_online(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    runtime = FakeRuntime({"arcade:a1": 1})
    monkeypatch.setattr(arcade_status, "runtime", runtime)

    assert await find_online_arcades(["a1", "a2"]) == {"a1"}
    assert runtime.pubsub.asked == [["arcade:a1", "arcade:a2"]]


async def test_no_arcades_asks_redis_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    runtime = FakeRuntime({})
    monkeypatch.setattr(arcade_status, "runtime", runtime)

    assert await find_online_arcades([]) == set()
    assert runtime.pubsub.asked == []


async def test_a_nudge_is_published_on_the_arcades_channel(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    runtime = FakeRuntime({})
    monkeypatch.setattr(arcade_nudge, "runtime", runtime)

    await publish_nudge("a1")

    assert runtime.pubsub.published == ["arcade:a1"]
