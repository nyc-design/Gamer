"""Tests for check_tool_selection, which says whether a selected tool can run in a session."""

from datetime import UTC, datetime
from typing import Any

from gamer_shared.contracts.arcade_contracts import ToolSelection

from app.models.database.session_models import Arcade
from app.models.database.shared_models import Release, ReleasePackage
from app.models.database.tool_models import Tool
from app.services.tools.tool_methods import check_tool_selection

NOW = datetime(2026, 12, 17, tzinfo=UTC)

ARCADE = Arcade(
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


def release(version: str, arch: str = "arm64") -> Release:
    """Returns a release with one Linux package. `version` is the release's version. `arch` is the CPU the package was built for."""

    package = ReleasePackage(
        os="linux",
        arch=arch,
        storage_file_id="file-1",
        size_bytes=1,
        sha256="a" * 64,
        install="run_from_cache",
        executable="tool",
    )

    return Release(version=version, packages=[package])


def tool(**fields: Any) -> Tool:
    """Returns the tool "timekeeper", which runs on Linux and has no releases. `fields` replace or add fields of the tool."""

    values: dict[str, Any] = {
        "id": "timekeeper",
        "created_at": NOW,
        "updated_at": NOW,
        "name": "Timekeeper",
        "description": "Sets the clock the game sees.",
        "timing": "wraps_emulator",
        "host_os": ["linux"],
    }

    return Tool(**(values | fields))


def check(checked_tool: Tool, **selection: Any) -> str | None:
    """Checks `checked_tool` for a melonDS session of a Nintendo DS game on ARCADE. `selection` holds the chosen `version` and `options`."""

    return check_tool_selection(
        checked_tool,
        ToolSelection(tool_id=checked_tool.id, **selection),
        "melonds",
        None,
        "nds",
        ARCADE,
    )


def test_a_tool_without_limits_or_releases_can_run() -> None:
    assert check(tool()) is None


def test_a_disabled_tool_is_refused() -> None:
    assert check(tool(is_enabled=False)) == "The tool timekeeper is disabled."


def test_the_emulator_and_the_platform_must_be_listed_when_the_tool_lists_any() -> None:
    assert check(tool(emulators=["melonds"], platforms=["nds"])) is None
    assert "emulator melonds" in (check(tool(emulators=["dolphin"])) or "")
    assert "platform nds" in (check(tool(platforms=["gba"])) or "")


def test_the_arcade_os_is_matched_and_not_its_host_os() -> None:
    assert "does not run on linux" in (check(tool(host_os=["macos"])) or "")


def test_options_must_fit_the_options_schema() -> None:
    schema = {
        "type": "object",
        "properties": {"use_fake_time": {"type": "boolean"}},
        "additionalProperties": False,
    }
    timekeeper = tool(options_schema=schema)

    assert check(timekeeper, options={"use_fake_time": True}) is None

    refusal = check(timekeeper, options={"use_fake_time": "yes"})

    assert refusal is not None
    assert "$.use_fake_time" in refusal
    assert "'yes' is not of type 'boolean'" in refusal


def test_a_tool_with_releases_needs_a_package_for_the_arcade() -> None:
    timekeeper = tool(
        releases=[release("1.0"), release("2.0", arch="x86_64")], default_version="1.0"
    )

    assert check(timekeeper) is None
    assert check(timekeeper, version="3.0") == "The tool timekeeper has no version 3.0."
    assert "no package for linux on arm64" in (check(timekeeper, version="2.0") or "")


def test_a_tool_with_releases_and_no_default_needs_a_chosen_version() -> None:
    timekeeper = tool(releases=[release("1.0")])

    assert "no default version" in (check(timekeeper) or "")
    assert check(timekeeper, version="1.0") is None


def test_a_pc_game_session_needs_a_tool_that_lists_its_runner_or_lists_nothing() -> (
    None
):
    selection = ToolSelection(tool_id="timekeeper")

    def check_for_proton(checked_tool: Tool) -> str | None:
        return check_tool_selection(
            checked_tool, selection, None, "proton", "win", ARCADE
        )

    assert check_for_proton(tool()) is None
    assert check_for_proton(tool(runners=["proton"])) is None
    assert (
        check_for_proton(tool(emulators=["melonds"]))
        == "The tool timekeeper does not support the runner proton."
    )
    assert "runner proton" in (check_for_proton(tool(runners=["steam"])) or "")


def test_a_tool_for_runners_is_refused_in_an_emulator_session() -> None:
    assert (
        check(tool(runners=["proton"]))
        == "The tool timekeeper does not support the emulator melonds."
    )
