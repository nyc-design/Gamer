"""`RedisPubSub` against a client that records the command and returns a prepared answer."""

from typing import Any

import pytest
from gamer_shared.cache import pubsub
from gamer_shared.cache.pubsub import PubSubUnavailableError, RedisPubSub
from gamer_shared.core.settings import SharedSettings


class FakeClient:
    def __init__(self, answer: Any) -> None:
        self.answer = answer
        self.commands: list[list[str]] = []

    async def execute(self, command: list[str]) -> Any:
        self.commands.append(command)

        if isinstance(self.answer, Exception):
            raise self.answer

        return self.answer


def make_pubsub(
    monkeypatch: pytest.MonkeyPatch, client: FakeClient | None
) -> RedisPubSub:
    monkeypatch.setattr(pubsub, "create_redis_client", lambda settings: client)

    return RedisPubSub(SharedSettings())


async def test_subscriber_counts_asks_once_for_every_channel(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client = FakeClient(["arcade:a1", 1, "arcade:a2", "0"])

    counts = await make_pubsub(monkeypatch, client).subscriber_counts(
        ["arcade:a1", "arcade:a2"]
    )

    assert counts == {"arcade:a1": 1, "arcade:a2": 0}
    assert client.commands == [["PUBSUB", "NUMSUB", "arcade:a1", "arcade:a2"]]


async def test_no_channels_asks_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    client = FakeClient([])

    assert await make_pubsub(monkeypatch, client).subscriber_counts([]) == {}
    assert client.commands == []


async def test_publish_returns_how_many_subscribers_got_the_message(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client = FakeClient(1)

    assert await make_pubsub(monkeypatch, client).publish("arcade:a1") == 1
    assert client.commands == [["PUBLISH", "arcade:a1", ""]]


@pytest.mark.parametrize(
    "client",
    [None, FakeClient(RuntimeError("timeout")), FakeClient(["arcade:a1"])],
    ids=["not configured", "call failed", "unexpected answer"],
)
async def test_a_failure_is_never_read_as_no_subscribers(
    monkeypatch: pytest.MonkeyPatch, client: FakeClient | None
) -> None:
    with pytest.raises(PubSubUnavailableError):
        await make_pubsub(monkeypatch, client).subscriber_counts(["arcade:a1"])
