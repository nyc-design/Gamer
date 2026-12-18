"""The helpers of `start_session` that need nothing but their arguments or the database."""

from datetime import UTC, datetime
from typing import Any

import pytest
from gamer_shared.contracts.arcade_contracts import SessionConfigurations

from app.models.database.configuration_models import (
    AppearanceConfiguration,
    ControllerConfiguration,
    EmulatorConfiguration,
    HotkeysConfiguration,
    StoredConfiguration,
)
from app.models.database.session_models import Command, Session, SessionSave
from app.services.configurations import configuration_methods
from app.services.configurations.configuration_methods import (
    check_session_configuration,
    fill_configuration_defaults,
)
from app.services.sessions.session_methods import build_session_details

NOW = datetime(2026, 12, 15, tzinfo=UTC)
STAMPS = {"created_at": NOW, "updated_at": NOW}


def command(kind: str, status: str = "queued", **fields: Any) -> Command:
    return Command(
        id=f"command-{kind}",
        arcade_id="arcade-1",
        session_id="session-1",
        kind=kind,
        status=status,
        **STAMPS,
        **fields,
    )


SESSION = Session(
    id="session-1",
    user_id="user-1",
    arcade_id="arcade-1",
    game_ids=["nds-game"],
    launched_game_id="nds-game",
    platform="nds",
    emulator_id="melonds",
    emulator_version="1.1",
    saves=[SessionSave(slot_id="slot-nds", base_version_id="slot-nds-v3")],
    **STAMPS,
)


def test_a_new_session_has_one_stage_per_command_and_an_empty_connection() -> None:
    details = build_session_details(SESSION, [command("boot"), command("stream")])

    assert [stage.kind for stage in details.stages] == ["boot", "stream"]
    assert details.save_slot_ids == ["slot-nds"]
    assert details.connection.pairing_pin is None
    assert details.started_at == NOW


def test_actions_and_later_apply_commands_are_not_stages() -> None:
    details = build_session_details(
        SESSION,
        [command("apply"), command("launch"), command("action"), command("apply")],
    )

    assert [stage.kind for stage in details.stages] == ["apply", "launch"]


def test_the_connection_comes_from_the_boot_network_and_stream_results() -> None:
    details = build_session_details(
        SESSION,
        [
            command("boot", "succeeded", result={"stream_address": "192.168.1.20"}),
            command(
                "network",
                "succeeded",
                result={
                    "status": "connected",
                    "name": "desk",
                    "addresses": ["100.64.0.2"],
                },
            ),
            command("stream", "succeeded", result={"pin": "1234", "port": 47998}),
        ],
    )

    assert details.connection.local_address == "192.168.1.20"
    assert details.connection.tailnet_name == "desk"
    assert details.connection.tailnet_addresses == ["100.64.0.2"]
    assert details.connection.pairing_pin == "1234"
    assert details.connection.port == 47998


def test_a_waiting_network_command_gives_the_approval_link() -> None:
    waiting = command(
        "network",
        "claimed",
        progress={"stage": "needs_approval", "url": "https://login.example/a"},
    )

    details = build_session_details(SESSION, [waiting])

    assert details.connection.tailnet_approval_url == "https://login.example/a"
    assert details.connection.tailnet_name is None


@pytest.mark.parametrize(
    ("configuration", "kind", "fits"),
    [
        (HotkeysConfiguration(id="keys", name="Keys", **STAMPS), "hotkeys", True),
        (HotkeysConfiguration(id="keys", name="Keys", **STAMPS), "controller", False),
        (
            EmulatorConfiguration(
                id="fast", name="Fast", emulator_id="melonds", **STAMPS
            ),
            "emulator",
            True,
        ),
        (
            EmulatorConfiguration(id="fast", name="Fast", emulator_id="mgba", **STAMPS),
            "emulator",
            False,
        ),
        (
            EmulatorConfiguration(
                id="fast", name="Fast", emulator_id="melonds", platform="gba", **STAMPS
            ),
            "emulator",
            False,
        ),
        (
            ControllerConfiguration(id="pad", name="Pad", platform="nds", **STAMPS),
            "controller",
            True,
        ),
        (
            ControllerConfiguration(id="pad", name="Pad", platform="gba", **STAMPS),
            "controller",
            False,
        ),
        (AppearanceConfiguration(id="crt", name="CRT", **STAMPS), "appearance", True),
        (
            AppearanceConfiguration(id="crt", name="CRT", platforms=["gba"], **STAMPS),
            "appearance",
            False,
        ),
    ],
)
def test_a_configuration_is_checked_against_the_session(
    configuration: Any, kind: Any, fits: bool
) -> None:
    refusal = check_session_configuration(configuration, kind, "melonds", "nds")

    assert (refusal is None) == fits


class FakeConfigurations:
    def __init__(self, records: list[Any]) -> None:
        self.records = records
        self.reads = 0

    async def find_many(self, filter: dict[str, Any], **options: Any) -> list[Any]:
        self.reads += 1

        return [
            StoredConfiguration(record)
            for record in sorted(self.records, key=lambda record: record.id)
            if record.user_id is None
            and record.is_system_default
            and record.kind in filter["kind"]["$in"]
        ]


class FakeRuntime:
    def __init__(self, records: list[Any]) -> None:
        self.configurations = FakeConfigurations(records)


SYSTEM_DEFAULTS = [
    HotkeysConfiguration(id="keys", name="Keys", is_system_default=True, **STAMPS),
    EmulatorConfiguration(
        id="mgba-fast",
        name="Fast",
        emulator_id="mgba",
        is_system_default=True,
        **STAMPS,
    ),
    EmulatorConfiguration(
        id="melonds-fast",
        name="Fast",
        emulator_id="melonds",
        is_system_default=True,
        **STAMPS,
    ),
    ControllerConfiguration(
        id="pad-gba", name="Pad", platform="gba", is_system_default=True, **STAMPS
    ),
    ControllerConfiguration(
        id="pad-nds", name="Pad", platform="nds", is_system_default=True, **STAMPS
    ),
    # Not a default, and a user's own configuration is never one.
    AppearanceConfiguration(id="plain", name="Plain", **STAMPS),
    AppearanceConfiguration(
        id="mine", name="Mine", user_id="user-1", is_system_default=True, **STAMPS
    ),
]


async def test_system_defaults_fill_only_the_kinds_the_request_left_out(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(configuration_methods, "runtime", FakeRuntime(SYSTEM_DEFAULTS))

    filled = await fill_configuration_defaults(
        SessionConfigurations(hotkeys_configuration_id="my-keys"), "melonds", "nds"
    )

    assert filled.hotkeys_configuration_id == "my-keys"
    assert filled.emulator_configuration_id == "melonds-fast"
    assert filled.controller_configuration_id == "pad-nds"
    assert filled.appearance_configuration_id is None


async def test_a_pc_game_session_gets_no_default_emulator_configuration(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(configuration_methods, "runtime", FakeRuntime(SYSTEM_DEFAULTS))

    filled = await fill_configuration_defaults(SessionConfigurations(), None, "win")

    assert filled.hotkeys_configuration_id == "keys"
    assert filled.emulator_configuration_id is None
    assert filled.controller_configuration_id is None


async def test_a_complete_request_is_kept_and_reads_nothing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_runtime = FakeRuntime(SYSTEM_DEFAULTS)
    monkeypatch.setattr(configuration_methods, "runtime", fake_runtime)
    requested = SessionConfigurations(
        emulator_configuration_id="a",
        hotkeys_configuration_id="b",
        controller_configuration_id="c",
        appearance_configuration_id="d",
    )

    assert await fill_configuration_defaults(requested, "melonds", "nds") == requested
    assert fake_runtime.configurations.reads == 0
