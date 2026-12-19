"""`check_firmware_requirements` against a small profile written for the test, and the RetroBIOS client against the real RetroBIOS profiles when `scripts/fetch_retrobios.py` has been run."""

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from app.models.database.emulator_models import Emulator, FirmwareFile
from app.services.clients.retrobios_client import PROFILES_DIR, RetroBiosClient
from app.services.emulators import firmware_methods
from app.services.emulators.firmware_methods import check_firmware_requirements

NOW = datetime(2026, 12, 15, tzinfo=UTC)

PROFILE = """
emulator: Test
files:
  - name: bios7.bin
    system: nintendo-ds
    required: true
    size: 16384
    validation: {core: [size], upstream: [size, crc32]}
    crc32: 1280F0D5
  - name: firmware.bin
    system: nintendo-ds
    required: false
    min_size: 262144
    max_size: 524288
    validation: [size]
  - name: dsi_bios7.bin
    system: nintendo-dsi
    required: true
  - name: keys.txt
    required: true
    validation: [sha256]
"""


def firmware(
    file_name: str, size_bytes: int = 1, crc32: str = "00000000"
) -> FirmwareFile:
    return FirmwareFile(
        id=file_name,
        created_at=NOW,
        updated_at=NOW,
        user_id="user-1",
        platform="nds",
        file_name=file_name,
        storage_file_id=f"file-{file_name}",
        size_bytes=size_bytes,
        sha1="0" * 40,
        md5="0" * 32,
        crc32=crc32,
        retrobios_version="test",
    )


class FakeFirmwareFiles:
    def __init__(self, records: list[FirmwareFile]) -> None:
        self.records = records

    async def find(self, filter: dict[str, Any]) -> list[FirmwareFile]:
        return self.records


class FakeRuntime:
    def __init__(self, records: list[FirmwareFile]) -> None:
        self.firmware_files = FakeFirmwareFiles(records)


def emulator(retrobios_emulator: str | None = "test") -> Emulator:
    return Emulator(
        id="melonds",
        created_at=NOW,
        updated_at=NOW,
        name="melonDS",
        platforms=[],
        releases=[],
        default_version="1.1",
        config_format="toml",
        retrobios_emulator=retrobios_emulator,
    )


@pytest.fixture
def uploaded(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> list[FirmwareFile]:
    records: list[FirmwareFile] = []
    (tmp_path / "test.yml").write_text(PROFILE)
    monkeypatch.setattr(firmware_methods, "retrobios_client", RetroBiosClient(tmp_path))
    monkeypatch.setattr(firmware_methods, "runtime", FakeRuntime(records))

    return records


async def test_required_files_of_the_platform_are_missing_until_uploaded(
    uploaded: list[FirmwareFile],
) -> None:
    check = await check_firmware_requirements("user-1", emulator(), "nds")

    # firmware.bin is not required, and dsi_bios7.bin belongs to another system.
    assert check.missing == ["bios7.bin", "keys.txt"]
    assert check.rejected == []


async def test_a_good_dump_passes_whatever_the_case_of_its_hash(
    uploaded: list[FirmwareFile],
) -> None:
    uploaded += [firmware("bios7.bin", 16384, "1280f0d5"), firmware("keys.txt")]

    check = await check_firmware_requirements("user-1", emulator(), "nds")

    assert check.missing == []
    # keys.txt is checked by SHA-256 only, which is not stored, so no check is made for it.
    assert check.rejected == []


async def test_a_wrong_hash_or_size_is_rejected(uploaded: list[FirmwareFile]) -> None:
    uploaded += [
        firmware("bios7.bin", 16384, "ffffffff"),
        firmware("firmware.bin", 131072),
        firmware("keys.txt"),
    ]

    check = await check_firmware_requirements("user-1", emulator(), "nds")

    assert check.rejected == ["bios7.bin", "firmware.bin"]


async def test_an_emulator_without_a_profile_needs_no_firmware(
    uploaded: list[FirmwareFile],
) -> None:
    check = await check_firmware_requirements("user-1", emulator(None), "nds")

    assert check.missing == []


@pytest.mark.skipif(
    not PROFILES_DIR.is_dir(), reason="run scripts/fetch_retrobios.py first"
)
def test_every_pinned_retrobios_profile_can_be_read() -> None:
    client = RetroBiosClient()

    for profile_path in PROFILES_DIR.glob("*.yml"):
        client.get_emulator_profile(profile_path.stem)

    melonds_files = {
        file.file_name for file in client.get_emulator_profile("melonds").files
    }

    assert {"bios7.bin", "bios9.bin", "firmware.bin"} <= melonds_files
