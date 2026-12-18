"""`start_session` with the database and every helper replaced, so each test shows one decision of the endpoint. The helpers that are still stubs, and the stand-ins for the Library API and Saves API clients, are replaced by functions that answer from the test's `World`."""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

import pytest
from fastapi.testclient import TestClient
from gamer_shared.cache.pubsub import PubSubUnavailableError
from gamer_shared.contracts.arcade_contracts import SessionDetails

from app.api import session_route
from app.main import app
from app.models.database.emulator_models import (
    Emulator,
    EmulatorCapabilities,
    PlatformSupport,
)
from app.models.database.runner_models import Runner
from app.models.database.session_models import Arcade, Session
from app.models.database.shared_models import Release, ReleasePackage
from app.services.clients.library_client import LibraryGame
from app.services.clients.saves_client import SaveCheckout, SaveSlotSummary
from app.services.emulators.firmware_methods import FirmwareCheck

NOW = datetime(2026, 12, 15, tzinfo=UTC)


class FakeCollection:
    """Holds documents in a list and answers the two calls `start_session` makes: `find_one` with a filter of equal fields, and `update`, which it only records."""

    def __init__(self, *documents: Any) -> None:
        self.documents = list(documents)
        self.updates: list[tuple[dict[str, Any], dict[str, Any]]] = []

    async def find_one(self, filter: dict[str, Any]) -> Any:
        for document in self.documents:
            if all(
                getattr(document, name) == value
                for name, value in filter.items()
                if not isinstance(value, dict)
            ):
                return document

        return None

    async def update(self, filter: dict[str, Any], update: dict[str, Any]) -> int:
        self.updates.append((filter, update))

        return 1


@dataclass
class FakeRuntime:
    arcades: FakeCollection
    emulators: FakeCollection
    tools: FakeCollection = field(default_factory=FakeCollection)
    configurations: FakeCollection = field(default_factory=FakeCollection)
    sessions: FakeCollection = field(default_factory=FakeCollection)
    commands: FakeCollection = field(default_factory=FakeCollection)


@dataclass
class World:
    """What the replaced helpers answer, and what the endpoint asked them to do."""

    online: bool = True
    games: list[LibraryGame] = field(
        default_factory=lambda: [
            LibraryGame(game_id="gba-game", platform="gba"),
            LibraryGame(game_id="nds-game", platform="nds"),
        ]
    )
    slots: dict[str, SaveSlotSummary] = field(
        default_factory=lambda: {
            "slot-nds": SaveSlotSummary(
                slot_id="slot-nds", kind="save", game_id="nds-game"
            ),
            "slot-gba": SaveSlotSummary(
                slot_id="slot-gba", kind="save", game_id="gba-game"
            ),
            "slot-other": SaveSlotSummary(
                slot_id="slot-other", kind="save", game_id="another-game"
            ),
        }
    )
    held_slots: set[str] = field(default_factory=set)
    firmware: FirmwareCheck = field(default_factory=FirmwareCheck)
    queue_fails: bool = False
    checked_out: list[str] = field(default_factory=list)
    released: list[str] = field(default_factory=list)
    stored: list[Session] = field(default_factory=list)
    nudged: list[str] = field(default_factory=list)
    runners: list[Runner] = field(default_factory=list)
    default_sigil_emulators: dict[str, str] = field(default_factory=dict)
    firmware_checks: int = 0
    steam_login: bool = False
    sigil_emulators: list[str | None] = field(default_factory=list)


@pytest.fixture
def world(monkeypatch: pytest.MonkeyPatch) -> World:
    world = World()
    arcade = Arcade(
        id="arcade-1",
        created_at=NOW,
        updated_at=NOW,
        user_id="user-1",
        name="Desk",
        os="linux",
        arch="arm64",
        host_os="macos",
        credential_sha256="0" * 64,
    )
    melonds = Emulator(
        id="melonds",
        created_at=NOW,
        updated_at=NOW,
        name="melonDS",
        platforms=[
            PlatformSupport(
                platform="nds",
                capabilities=EmulatorCapabilities(
                    save_shape="single", closes_saves_after_write=True
                ),
            )
        ],
        releases=[
            Release(
                version="1.1",
                packages=[
                    ReleasePackage(
                        os="linux",
                        arch="arm64",
                        storage_file_id="file-1",
                        size_bytes=1,
                        sha256="0" * 64,
                        install="run_from_cache",
                        executable="melonDS",
                    )
                ],
            )
        ],
        default_version="1.1",
        config_format="toml",
        sigil_emulator="melonds",
    )
    fake_runtime = FakeRuntime(
        arcades=FakeCollection(arcade), emulators=FakeCollection(melonds)
    )

    async def find_online_arcades(arcade_ids: list[str]) -> set[str]:
        return set(arcade_ids) if world.online else set()

    async def get_games(user_id: str, game_ids: list[str]) -> list[LibraryGame]:
        return [game for game in world.games if game.game_id in game_ids]

    async def get_save_slot(user_id: str, save_slot_id: str) -> SaveSlotSummary | None:
        return world.slots.get(save_slot_id)

    async def check_firmware_requirements(*arguments: Any) -> FirmwareCheck:
        world.firmware_checks += 1

        return world.firmware

    async def find_default_emulator(platform: str) -> Any:
        sigil_emulator = world.default_sigil_emulators.get(platform)

        if sigil_emulator is None:
            return None

        return melonds.model_copy(update={"sigil_emulator": sigil_emulator})

    async def has_steam_login(user_id: str) -> bool:
        return world.steam_login

    async def find_runner(source: str, platform: str) -> Runner | None:
        return next(
            (
                runner
                for runner in world.runners
                if source in runner.sources and platform in runner.platforms
            ),
            None,
        )

    async def fill_configuration_defaults(
        user_id: str, requested: Any, emulator_id: str | None, platform: str
    ) -> Any:
        return requested

    async def check_out_save_slot(
        user_id: str,
        save_slot_id: str,
        session_id: str,
        arcade_id: str,
        sigil_emulator: str | None,
    ) -> SaveCheckout | None:
        if save_slot_id in world.held_slots:
            return None

        world.checked_out.append(save_slot_id)
        world.sigil_emulators.append(sigil_emulator)

        return SaveCheckout(
            base_version_id=f"{save_slot_id}-v3",
            base_hash="abc",
            native_paths=[f"saves/{save_slot_id}.sav"],
        )

    async def release_save_checkout(save_slot_id: str, session_id: str) -> None:
        world.released.append(save_slot_id)

    async def store_new_session(session: Session) -> None:
        world.stored.append(session)

    async def queue_start_commands(session: Session, unfinished_shutdown: Any) -> list:
        if world.queue_fails:
            raise RuntimeError("the queue is unavailable")

        return []

    async def publish_nudge(arcade_id: str) -> None:
        world.nudged.append(arcade_id)

    def build_session_details(session: Session, commands: list) -> SessionDetails:
        return SessionDetails(
            session_id=session.id,
            status=session.status,
            arcade_id=session.arcade_id,
            game_ids=session.game_ids,
            platform=session.platform,
            emulator_id=session.emulator_id,
            emulator_version=session.emulator_version,
            runner_id=session.runner_id,
            runner_version=session.runner_version,
            save_slot_ids=[save.slot_id for save in session.saves],
            configurations=session.configurations,
            stages=[],
            started_at=session.created_at,
        )

    monkeypatch.setattr(session_route, "runtime", fake_runtime)

    for replacement in (
        find_online_arcades,
        get_games,
        get_save_slot,
        check_firmware_requirements,
        find_runner,
        find_default_emulator,
        has_steam_login,
        fill_configuration_defaults,
        check_out_save_slot,
        release_save_checkout,
        store_new_session,
        queue_start_commands,
        publish_nudge,
        build_session_details,
    ):
        monkeypatch.setattr(session_route, replacement.__name__, replacement)

    world.runtime = fake_runtime  # type: ignore[attr-defined]

    return world


def start(**changes: Any):
    body = {
        "arcade_id": "arcade-1",
        "launch_game_id": "nds-game",
        "other_game_ids": ["gba-game"],
        "emulator_id": "melonds",
        "save_slot_ids": ["slot-nds"],
    } | changes

    return TestClient(app, raise_server_exceptions=False).post(
        "/api/sessions", headers={"X-User-Id": "user-1"}, json=body
    )


def test_a_session_starts_with_its_launch_game_in_the_emulator(world: World) -> None:
    response = start()

    assert response.status_code == 201
    assert response.json()["platform"] == "nds"
    assert response.json()["emulator_version"] == "1.1"

    session = world.stored[0]

    assert session.launched_game_id == "nds-game"
    assert session.game_ids == ["nds-game", "gba-game"]
    assert session.saves[0].base_version_id == "slot-nds-v3"
    assert session.saves[0].native_paths == ["saves/slot-nds.sav"]
    assert world.nudged == ["arcade-1"]
    assert world.released == []


def test_another_users_arcade_is_not_found(world: World) -> None:
    response = TestClient(app).post(
        "/api/sessions",
        headers={"X-User-Id": "user-2"},
        json={
            "arcade_id": "arcade-1",
            "launch_game_id": "nds-game",
            "emulator_id": "melonds",
            "save_slot_ids": ["slot-nds"],
        },
    )

    assert response.status_code == 404


def test_an_offline_arcade_is_refused(world: World) -> None:
    world.online = False

    assert start().status_code == 409
    assert world.checked_out == []


def test_a_redis_outage_is_not_read_as_offline(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def find_online_arcades(arcade_ids: list[str]) -> set[str]:
        raise PubSubUnavailableError

    monkeypatch.setattr(session_route, "find_online_arcades", find_online_arcades)

    assert start().status_code == 503


def test_a_game_the_user_does_not_have_is_not_found(world: World) -> None:
    assert start(other_game_ids=["unknown"]).status_code == 404
    assert start(launch_game_id="unknown").status_code == 404


def test_a_launch_game_the_emulator_does_not_run_is_refused(world: World) -> None:
    response = start(
        launch_game_id="gba-game",
        other_game_ids=["nds-game"],
        save_slot_ids=["slot-gba"],
    )

    assert response.status_code == 422
    assert "does not run gba" in response.json()["detail"]


def test_a_save_slot_of_a_game_outside_the_session_is_refused(world: World) -> None:
    assert start(save_slot_ids=["slot-other"]).status_code == 422
    assert world.checked_out == []


def test_two_save_slots_of_one_game_are_refused(world: World) -> None:
    world.slots["slot-nds-2"] = SaveSlotSummary(
        slot_id="slot-nds-2", kind="save", game_id="nds-game"
    )

    assert start(save_slot_ids=["slot-nds", "slot-nds-2"]).status_code == 422


def test_a_state_slot_needs_an_emulator_with_save_states(world: World) -> None:
    world.slots["slot-nds"] = SaveSlotSummary(
        slot_id="slot-nds", kind="state", game_id="nds-game"
    )

    assert start().status_code == 422


def test_a_version_the_emulator_does_not_have_is_refused(world: World) -> None:
    assert start(emulator_version="0.1").status_code == 422


def test_missing_firmware_is_named(world: World) -> None:
    world.firmware = FirmwareCheck(missing=["bios7.bin"])

    response = start()

    assert response.status_code == 409
    assert "bios7.bin" in response.json()["detail"]
    assert world.checked_out == []


def test_a_held_save_slot_releases_the_slots_already_checked_out(world: World) -> None:
    world.held_slots = {"slot-gba"}

    response = start(save_slot_ids=["slot-nds", "slot-gba"])

    assert response.status_code == 409
    assert world.released == ["slot-nds"]
    assert world.stored == []


def test_a_failure_after_the_checkout_fails_the_session_and_frees_its_slots(
    world: World,
) -> None:
    world.queue_fails = True

    response = start(save_slot_ids=["slot-nds", "slot-gba"])

    assert response.status_code == 500
    assert world.released == ["slot-nds", "slot-gba"]
    assert world.nudged == []

    session_updates = world.runtime.sessions.updates  # type: ignore[attr-defined]

    assert session_updates[0][1]["$set"]["status"] == "failed"
    assert world.runtime.commands.updates[0][1]["$set"]["status"] == "cancelled"  # type: ignore[attr-defined]


def add_pc_game(world: World, source: str = "repack") -> None:
    """Adds the PC game "pc-game" for Windows with the save slot "slot-pc", and the Proton runner, which is part of the Gamer image and starts every PC game here. `source` is the game's source."""

    world.games.append(
        LibraryGame(game_id="pc-game", platform="win", source=source)  # type: ignore[arg-type]
    )
    world.slots["slot-pc"] = SaveSlotSummary(
        slot_id="slot-pc", kind="save", game_id="pc-game"
    )
    world.runners.append(
        Runner(
            id="proton",
            created_at=NOW,
            updated_at=NOW,
            name="Proton",
            sources=["portable", "repack", "steam"],
            platforms=["win"],
        )
    )


def start_pc_game(**changes: Any):
    return start(
        **(
            {
                "launch_game_id": "pc-game",
                "other_game_ids": [],
                "emulator_id": None,
                "save_slot_ids": ["slot-pc"],
            }
            | changes
        )
    )


def test_a_pc_game_starts_with_the_runner_for_its_source(world: World) -> None:
    add_pc_game(world)

    response = start_pc_game()

    assert response.status_code == 201
    assert response.json()["runner_id"] == "proton"
    assert response.json()["emulator_id"] is None

    session = world.stored[0]

    assert session.launched_game_id == "pc-game"
    assert session.platform == "win"
    assert session.runner_version is None
    assert world.firmware_checks == 0
    assert world.sigil_emulators == [None]


def test_a_launch_game_that_is_not_a_pc_game_needs_an_emulator(world: World) -> None:
    response = start(emulator_id=None)

    assert response.status_code == 422
    assert "needs an emulator" in response.json()["detail"]


def test_the_emulator_is_ignored_when_the_launch_game_is_a_pc_game(
    world: World,
) -> None:
    add_pc_game(world)

    response = start_pc_game(emulator_id="melonds", other_game_ids=["nds-game"])

    assert response.status_code == 201
    assert response.json()["runner_id"] == "proton"
    assert response.json()["emulator_id"] is None

    session = world.stored[0]

    assert session.launched_game_id == "pc-game"
    assert session.game_ids == ["pc-game", "nds-game"]
    assert world.firmware_checks == 0


def test_a_pc_game_beside_the_launch_game_does_not_change_the_emulator_session(
    world: World,
) -> None:
    add_pc_game(world)

    response = start(other_game_ids=["pc-game"])

    assert response.status_code == 201
    assert response.json()["emulator_id"] == "melonds"
    assert world.stored[0].launched_game_id == "nds-game"


def test_a_pc_game_without_a_runner_is_refused(world: World) -> None:
    add_pc_game(world)
    world.runners.clear()

    response = start_pc_game()

    assert response.status_code == 422
    assert response.json()["detail"] == "No runner starts repack games for win."
    assert world.checked_out == []


def test_a_steam_game_needs_a_steam_login(world: World) -> None:
    add_pc_game(world, source="steam")

    response = start_pc_game()

    assert response.status_code == 409
    assert "Log in to Steam" in response.json()["detail"]
    assert world.checked_out == []

    world.steam_login = True

    assert start_pc_game().status_code == 201


def test_a_state_slot_is_refused_for_a_pc_game(world: World) -> None:
    add_pc_game(world)
    world.slots["slot-pc"].kind = "state"

    response = start_pc_game()

    assert response.status_code == 422
    assert "the runner proton has no save states on win" in response.json()["detail"]


def test_a_save_of_another_game_is_checked_out_for_its_platforms_default_emulator(
    world: World,
) -> None:
    add_pc_game(world)
    world.default_sigil_emulators["gba"] = "mgba"

    response = start(
        other_game_ids=["gba-game", "pc-game"],
        save_slot_ids=["slot-nds", "slot-gba", "slot-pc"],
    )

    assert response.status_code == 201
    # The launch game's slot uses the session's emulator, the GBA game's slot the default emulator for GBA, and the PC game's slot none.
    assert world.sigil_emulators == ["melonds", "mgba", None]


def test_a_state_slot_of_another_game_is_not_checked_against_the_runner(
    world: World,
) -> None:
    add_pc_game(world)
    world.slots["slot-nds"].kind = "state"

    response = start_pc_game(
        other_game_ids=["nds-game"], save_slot_ids=["slot-pc", "slot-nds"]
    )

    assert response.status_code == 201
