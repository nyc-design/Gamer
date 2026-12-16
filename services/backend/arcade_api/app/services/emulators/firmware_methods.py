# arcade_api/app/services/emulators/firmware_methods.py

"""The firmware (BIOS, firmware and key files) that an emulator needs. Gamer keeps no firmware list of its own: what each emulator needs comes from RetroBIOS, through `app/services/clients/retrobios_client.py`.

A firmware file is identified once, when the user uploads it, and the result is stored on its FirmwareFile record. Starting a session only compares stored results with RetroBIOS's requirements, so it never downloads or hashes a file. The upload steps follow RomM's (`backend/models/firmware.py`): hash the file, mark a known dump as verified, and keep an unknown file.
"""

from dataclasses import dataclass, field
from pathlib import Path

from app.core.runtime import runtime
from app.models.database.emulator_models import Emulator
from app.services.clients.retrobios_client import retrobios_client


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

    # Ask the RetroBIOS client for the files of the emulator's profile that belong to `platform`. The profile lists every file the emulator reads, with its system, whether it is required, and the size and hashes a good dump has. The client keeps the files whose system is one of RetroBIOS's systems for the platform, and those that name no system, which the emulator reads whatever it plays.
    profile_files = retrobios_client.get_platform_files(
        emulator.retrobios_emulator, platform
    )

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

        # Report as rejected a file the user did upload, when the size or a hash stored on the record at upload differs from what the profile gives. Only the checks the profile lists for the file are made, and of those only the ones the client can make from stored values.
        elif (
            profile_file.first_failed_check(
                size_bytes=record.size_bytes,
                crc32=record.crc32,
                md5=record.md5,
                sha1=record.sha1,
            )
            is not None
            and profile_file.file_name not in check.rejected
        ):
            check.rejected.append(profile_file.file_name)

    # Return the two lists.
    return check
