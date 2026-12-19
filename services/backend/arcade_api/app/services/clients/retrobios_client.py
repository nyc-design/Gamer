# arcade_api/app/services/clients/retrobios_client.py

"""Gamer's client for RetroBIOS (github.com/Abdess/retrobios, MIT for its scripts and metadata), which knows which BIOS, firmware and key files each emulator reads and how to recognise a good dump. RetroBIOS is data files and not a service, so this client reads files and makes no network call.

The client reads the emulator profiles in RetroBIOS's `emulators/` folder. `scripts/fetch_retrobios.py` puts the profiles of one pinned commit into the image when it is built. RetroBIOS's `database.json`, which lists known files by hash, is not read yet.
"""

from pathlib import Path, PurePosixPath
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict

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

# The checks of a profile file that can be made from a file's size and three hashes. A profile can also ask for checks such as "sha256" or "signature", which need the file itself.
STORED_CHECKS = ("size", "crc32", "md5", "sha1")


def is_accepted(expected: Any, actual: Any) -> bool:
    """Returns whether `actual` is the value, or one of the values, that a profile gives in `expected`. Hashes are compared without regard to upper and lower case."""

    values = expected if isinstance(expected, list) else [expected]

    return str(actual).lower() in {str(value).lower() for value in values}


class ProfileFile(BaseModel):
    """One file that an emulator reads, as its RetroBIOS profile lists it. Only the fields this client uses are read."""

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

    def first_failed_check(
        self, *, size_bytes: int, crc32: str, md5: str, sha1: str
    ) -> str | None:
        """Returns the name of the first of this file's checks that a dump does not pass, e.g. "crc32", or None when it passes every check in `STORED_CHECKS` that the profile lists.

        `size_bytes`, `crc32`, `md5` and `sha1` describe the dump, for example as stored when a user uploaded it.
        """

        actual = {"crc32": crc32, "md5": md5, "sha1": sha1}

        for check in self.checks:
            if check == "size":
                if self.size is not None and not is_accepted(self.size, size_bytes):
                    return check

                if (self.min_size is not None and size_bytes < self.min_size) or (
                    self.max_size is not None and size_bytes > self.max_size
                ):
                    return check

            elif check in actual:
                expected = getattr(self, check)

                if expected is not None and not is_accepted(expected, actual[check]):
                    return check

        return None


class EmulatorProfile(BaseModel):
    """The part of a RetroBIOS emulator profile that this client reads."""

    model_config = ConfigDict(extra="ignore")

    files: list[ProfileFile] = []


class RetroBiosClient:
    """Reads RetroBIOS's emulator profiles from a folder. A profile is read from disk once and then kept."""

    def __init__(self, profiles_dir: Path = PROFILES_DIR) -> None:
        self.profiles_dir = profiles_dir
        self._profiles: dict[str, EmulatorProfile] = {}

    def get_emulator_profile(self, retrobios_emulator: str) -> EmulatorProfile:
        """Returns one emulator's profile.

        `retrobios_emulator` is the profile's name, e.g. "melonds", from an emulator record's `retrobios_emulator`. Raises FileNotFoundError when the folder holds no such profile, which means the emulator record names a profile that does not exist or the image was built without `scripts/fetch_retrobios.py`.
        """

        name = PurePosixPath(retrobios_emulator).name

        if name not in self._profiles:
            profile_path = self.profiles_dir / f"{name}.yml"
            document: dict[str, Any] = yaml.safe_load(profile_path.read_text()) or {}
            self._profiles[name] = EmulatorProfile.model_validate(
                {"files": document.get("files") or []}
            )

        return self._profiles[name]

    def get_platform_files(
        self, retrobios_emulator: str, platform: str
    ) -> list[ProfileFile]:
        """Returns the files of an emulator's profile that belong to one platform: those whose system is one of the RetroBIOS systems that `RETROBIOS_SYSTEMS` gives for the platform, and those that name no system, which the emulator reads whatever it plays.

        `retrobios_emulator` is the profile's name, as for `get_emulator_profile`. `platform` is one of Gamer's platform slugs, e.g. "nds".
        """

        systems = set(RETROBIOS_SYSTEMS.get(platform, []))

        return [
            profile_file
            for profile_file in self.get_emulator_profile(retrobios_emulator).files
            if not (profile_file.system or profile_file.systems)
            or systems & {profile_file.system, *profile_file.systems}
        ]


retrobios_client = RetroBiosClient()
