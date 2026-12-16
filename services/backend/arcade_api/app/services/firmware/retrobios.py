# arcade_api/app/services/firmware/retrobios.py

"""Gamer's adapter for RetroBIOS (github.com/Abdess/retrobios, MIT for its scripts and metadata), which knows which BIOS, firmware and key files each emulator needs and how to recognise a good dump. Gamer keeps no firmware list of its own. The adapter reads two parts of RetroBIOS's data: `database.json`, which lists known files by hash and is not read yet, and the emulator profiles in `emulators/`, which list the files each emulator reads and whether each is required. `scripts/fetch_retrobios.py` puts the profiles of one pinned commit into the image when it is built. The upload steps follow RomM's (`backend/models/firmware.py`): hash the file, mark a known dump as verified, and keep an unknown file.

A firmware file is identified once, when the user uploads it, and the result is stored on its FirmwareFile record. Starting a session only compares stored results with RetroBIOS's requirements, so it never downloads or hashes a file.
"""

from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path, PurePosixPath
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict

from app.core.runtime import runtime
from app.models.database.emulator_models import Emulator, FirmwareFile

# Where `scripts/fetch_retrobios.py` puts the emulator profiles when the image is built.
PROFILES_DIR = Path(__file__).resolve().parents[2] / "data" / "retrobios" / "emulators"

# RetroBIOS's system names for each of Gamer's platform slugs. A platform that is missing here has no system of its own in RetroBIOS, and then only the profile files that name no system apply to it.
RETROBIOS_SYSTEMS: dict[str, list[str]] = {
    "nes": ["nintendo-nes"],
    "snes": ["nintendo-snes"],
    "gb": ["nintendo-gb"],
    "gbc": ["nintendo-gbc"],
    "gba": ["nintendo-gba"],
    "nds": ["nintendo-ds"],
    "3ds": ["nintendo-3ds"],
    "ngc": ["nintendo-gamecube"],
    "wii": ["nintendo-wii"],
    "switch": ["nintendo-switch"],
    "psx": ["sony-playstation"],
    "ps2": ["sony-playstation-2"],
    "psp": ["sony-psp"],
    "psvita": ["sony-playstation-vita"],
    "dc": ["sega-dreamcast"],
    "saturn": ["sega-saturn"],
}

# The checks of a profile file that can be made from what a FirmwareFile record stores. A profile can also ask for checks such as "sha256" or "signature", which need the file itself and are not made at session start.
STORED_CHECKS = ("size", "crc32", "md5", "sha1")


class ProfileFile(BaseModel):
    """One file that an emulator reads, as its RetroBIOS profile lists it. Only the fields this adapter uses are read."""

    model_config = ConfigDict(extra="ignore")

    name: str
    # The file's name when the standalone emulator reads it, when that differs from `name`, which is then the libretro core's name for it.
    standalone_path: str | None = None
    # None, with an empty `systems`, for a file that is not tied to one system.
    system: str | None = None
    systems: list[str] = []
    required: bool | None = None
    # Each of these is one accepted value or a list of accepted values.
    size: int | list[int] | None = None
    min_size: int | None = None
    max_size: int | None = None
    crc32: str | list[str] | None = None
    md5: str | list[str] | None = None
    sha1: str | list[str] | None = None
    # The checks the emulator itself makes when it loads the file, e.g. ["size", "crc32"]. A profile of an emulator that is both standalone and a libretro core can give one list for each, as {"core": [...], "upstream": [...]}.
    validation: list[str] | dict[str, list[str]] | None = None

    @property
    def file_name(self) -> str:
        """The name a standalone emulator looks for, without folders, e.g. "bios7.bin"."""

        return PurePosixPath(self.standalone_path or self.name).name

    @property
    def checks(self) -> list[str]:
        """The checks to make. Gamer runs standalone emulators, so the "upstream" list is used when the profile gives two."""

        if isinstance(self.validation, dict):
            return self.validation.get("upstream") or self.validation.get("core") or []

        return self.validation or []


class EmulatorProfile(BaseModel):
    """The part of a RetroBIOS emulator profile that this adapter reads."""

    model_config = ConfigDict(extra="ignore")

    files: list[ProfileFile] = []


@lru_cache
def load_emulator_profile(retrobios_emulator: str) -> EmulatorProfile:
    """Reads one emulator's RetroBIOS profile from the data pinned into the image. The profile is read once for each process.

    `retrobios_emulator` is the profile's name, e.g. "melonds", from an emulator record's `retrobios_emulator`. Raises FileNotFoundError when the image holds no such profile, which means the emulator record names a profile that does not exist or the image was built without `scripts/fetch_retrobios.py`.
    """

    profile_path = PROFILES_DIR / f"{PurePosixPath(retrobios_emulator).name}.yml"
    document: dict[str, Any] = yaml.safe_load(profile_path.read_text()) or {}

    return EmulatorProfile.model_validate({"files": document.get("files") or []})


def accepted(expected: Any, actual: Any) -> bool:
    """Returns whether `actual` is the value, or one of the values, that a profile gives in `expected`. Hashes are compared without regard to upper and lower case."""

    values = expected if isinstance(expected, list) else [expected]

    return str(actual).lower() in {str(value).lower() for value in values}


def failed_check(profile_file: ProfileFile, record: FirmwareFile) -> str | None:
    """Returns the name of the first check of `profile_file` that the uploaded file `record` does not pass, e.g. "crc32", or None when it passes every check that can be made from the record."""

    for check in profile_file.checks:
        if check not in STORED_CHECKS:
            continue

        if check == "size":
            if profile_file.size is not None and not accepted(
                profile_file.size, record.size_bytes
            ):
                return check

            if (
                profile_file.min_size is not None
                and record.size_bytes < profile_file.min_size
            ) or (
                profile_file.max_size is not None
                and record.size_bytes > profile_file.max_size
            ):
                return check

            continue

        expected = getattr(profile_file, check)

        if expected is not None and not accepted(expected, getattr(record, check)):
            return check

    return None


@dataclass
class FirmwareIdentity:
    """What RetroBIOS's data says about the content of one file."""

    sha1: str
    md5: str
    crc32: str
    size_bytes: int
    # The names of the RetroBIOS firmware entries whose known-good hashes this file matches, e.g. ["bios7.bin"]. Empty when RetroBIOS does not know the content.
    known_as: list[str] = field(default_factory=list)


@dataclass
class FirmwareCheck:
    """Whether a user has the firmware an emulator needs."""

    # File names the emulator requires and the user has not uploaded, e.g. ["bios7.bin"].
    missing: list[str] = field(default_factory=list)
    # File names the user uploaded whose content the emulator does not accept, e.g. a dump from another region.
    rejected: list[str] = field(default_factory=list)


# STUB: identify_firmware
def identify_firmware(file_path: Path) -> FirmwareIdentity:
    """Hashes a file and looks its content up in the RetroBIOS dataset. Returns the hashes and the firmware entries the content matches. Called once, when a firmware file is uploaded.

    `file_path` is the uploaded file on local disk.
    """

    raise NotImplementedError


# IMPLEMENTED: check_firmware_requirements
async def check_firmware_requirements(
    user_id: str, emulator: Emulator, platform: str
) -> FirmwareCheck:
    """Compares what RetroBIOS says an emulator needs on one platform with the user's firmware files. Returns the required files that are missing and the uploaded files the emulator does not accept. Both lists are empty when the session can start. A file that RetroBIOS marks as optional is never reported as missing.

    `user_id` is the user whose FirmwareFile records are read from the database, with the identification stored at upload. `emulator` is the emulator record, whose `retrobios_emulator` names its RetroBIOS profile; an emulator without one needs no firmware. `platform` is a universal platform slug, e.g. "nds", which the adapter maps to RetroBIOS's system names, e.g. "nintendo-ds".
    """

    # Return an empty `FirmwareCheck` when the emulator's `retrobios_emulator` is None, because such an emulator needs no firmware.
    if emulator.retrobios_emulator is None:
        return FirmwareCheck()

    # Read the emulator's RetroBIOS profile with `load_emulator_profile`. It lists every file the emulator reads, with its system, whether it is required, and the size and hashes a good dump has.
    profile = load_emulator_profile(emulator.retrobios_emulator)

    # Keep the profile's files that belong to `platform`: those whose system is one of the RetroBIOS systems that `RETROBIOS_SYSTEMS` gives for the platform, and those that name no system, which the emulator reads whatever it plays.
    systems = set(RETROBIOS_SYSTEMS.get(platform, []))
    profile_files = [
        profile_file
        for profile_file in profile.files
        if not (profile_file.system or profile_file.systems)
        or systems & {profile_file.system, *profile_file.systems}
    ]

    # Query the database for the user's FirmwareFile records of `platform`.
    records = {
        record.file_name: record
        for record in await runtime.firmware_files.find(
            {"user_id": user_id, "platform": platform}
        )
    }

    check = FirmwareCheck()

    for profile_file in profile_files:
        record = records.get(profile_file.file_name)

        # Report as missing a file that is required and that the user has no record for with the same file name. A file that is not required is never reported as missing.
        if record is None:
            if profile_file.required and profile_file.file_name not in check.missing:
                check.missing.append(profile_file.file_name)

        # Report as rejected a file the user did upload, when the size or a hash stored on the record at upload differs from what the profile gives. Only the checks the profile lists for the file are made, and of those only the ones in `STORED_CHECKS`.
        elif (
            failed_check(profile_file, record) is not None
            and profile_file.file_name not in check.rejected
        ):
            check.rejected.append(profile_file.file_name)

    # Return the two lists.
    return check
