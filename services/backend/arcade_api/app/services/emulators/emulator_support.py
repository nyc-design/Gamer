# arcade_api/app/services/emulators/emulator_support.py

"""Which platforms an emulator runs. What firmware it needs there is in `app/services/firmware/retrobios.py`."""

from app.models.database.emulator_models import Emulator, PlatformSupport


# STUB: find_platform_support
def find_platform_support(emulator: Emulator, platform: str) -> PlatformSupport | None:
    """Returns how the emulator runs the given platform, or None when the emulator does not run it. The result holds the platform's capabilities, such as whether the emulator has save states there, and its companion platforms.

    `emulator` is the emulator record. `platform` is a universal platform slug, e.g. "nds".
    """

    raise NotImplementedError
