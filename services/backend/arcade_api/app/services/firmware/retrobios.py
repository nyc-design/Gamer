# arcade_api/app/services/firmware/retrobios.py

"""Gamer's adapter for RetroBIOS (github.com/Abdess/retrobios, MIT for its scripts and metadata), which knows which BIOS, firmware and key files each emulator needs and how to recognise a good dump. Gamer keeps no firmware list of its own. The adapter reads two parts of RetroBIOS's data: `database.json`, which lists known files by hash, and the emulator profiles in `emulators/`, which list the files each emulator reads and whether each is required. The upload steps follow RomM's (`backend/models/firmware.py`): hash the file, mark a known dump as verified, and keep an unknown file.

A firmware file is identified once, when the user uploads it, and the result is stored on its FirmwareFile record. Starting a session only compares stored results with RetroBIOS's requirements, so it never downloads or hashes a file.
"""

from dataclasses import dataclass, field
from pathlib import Path

from app.models.database.emulator_models import Emulator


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


# STUB: check_firmware_requirements
async def check_firmware_requirements(
    user_id: str, emulator: Emulator, platform: str
) -> FirmwareCheck:
    """Compares what RetroBIOS says an emulator needs on one platform with the user's firmware files. Returns the required files that are missing and the uploaded files the emulator does not accept. Both lists are empty when the session can start. A file that RetroBIOS marks as optional is never reported as missing.

    `user_id` is the user whose FirmwareFile records are read from the database, with the identification stored at upload. `emulator` is the emulator record, whose `retrobios_emulator` names its RetroBIOS profile; an emulator without one needs no firmware. `platform` is a universal platform slug, e.g. "nds", which the adapter maps to RetroBIOS's system names, e.g. "nintendo-ds".
    """

    # Return an empty `FirmwareCheck` when the emulator's `retrobios_emulator` is None, because such an emulator needs no firmware.

    # Read the emulator's RetroBIOS profile, which lists every file the emulator reads with its `system`, whether it is `required`, and the size and hashes a good dump has. Nothing loads the RetroBIOS data yet, so this step needs a loader in this file and a decision on how the data files reach the Arcade API.

    # Keep the profile's files whose `system` belongs to `platform`. RetroBIOS names systems its own way, for example "nintendo-ds" for Gamer's "nds", so this step needs a table from Gamer's platform slugs to RetroBIOS's system names.

    # Query the database for the user's FirmwareFile records of `platform`.

    # Report as missing each kept file that is `required` and that the user has no record for with the same file name. A file that is not required is never reported as missing.

    # Report as rejected each kept file that the user did upload, when the size or a hash stored on the record at upload differs from the value the profile gives for that check. Only the checks the profile lists for the file are made. For example, the melonDS profile checks `bios9.bin` by size and CRC-32.

    # Return the two lists.

    raise NotImplementedError
