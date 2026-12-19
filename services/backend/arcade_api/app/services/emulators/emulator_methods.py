# arcade_api/app/services/emulators/emulator_methods.py

"""Which platforms an emulator runs. What firmware it needs there is in `app/services/emulators/firmware_methods.py`."""

from app.core.runtime import runtime
from app.models.database.emulator_models import Emulator, PlatformSupport


# IMPLEMENTED: find_platform_support
def find_platform_support(emulator: Emulator, platform: str) -> PlatformSupport | None:
    """Returns how the emulator runs the given platform, or None when the emulator does not run it. The result holds the platform's capabilities, such as whether the emulator has save states there, there.

    `emulator` is the emulator record. `platform` is a universal platform slug, e.g. "nds".
    """

    return next(
        (support for support in emulator.platforms if support.platform == platform),
        None,
    )


# IMPLEMENTED: find_default_emulator
async def find_default_emulator(platform: str) -> Emulator | None:
    """Returns the enabled emulator that is Gamer's default for a platform, or None when the platform has none. For example, "gba" may give mGBA.

    `platform` is a universal platform slug. The default is the emulator whose entry for that platform has `is_default` set.
    """

    return await runtime.emulators.find_one(
        {
            "platforms": {"$elemMatch": {"platform": platform, "is_default": True}},
            "is_enabled": True,
        }
    )
