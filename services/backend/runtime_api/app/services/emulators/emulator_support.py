# runtime_api/app/services/emulators/emulator_support.py

"""What an emulator needs before it can play a platform for a user: support for the platform, and the user's firmware files."""

from app.models.database.emulator_models import Emulator, PlatformSupport


# STUB: find_platform_support
def find_platform_support(emulator: Emulator, platform: str) -> PlatformSupport | None:
    """Returns how the emulator runs the given platform, or None when the emulator does not run it. The result holds the platform's capabilities, such as whether the emulator has save states there, and its firmware requirements.

    `emulator` is the emulator record. `platform` is a universal platform slug, e.g. "nds".
    """

    raise NotImplementedError


# STUB: find_missing_firmware
async def find_missing_firmware(
    user_id: str, platform_support: PlatformSupport
) -> list[str]:
    """Returns the file names of the required firmware that the user has not uploaded for a platform, e.g. ["bios7.bin"]. Returns an empty list when nothing is missing.

    `user_id` is the user whose firmware files are read from the database. `platform_support` names the platform and lists the firmware the emulator needs there. A requirement whose `required` is False is never reported as missing.
    """

    raise NotImplementedError
