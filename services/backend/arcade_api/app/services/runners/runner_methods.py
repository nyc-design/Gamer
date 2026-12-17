# arcade_api/app/services/runners/runner_methods.py

"""Which runner starts a PC game."""

from gamer_shared.contracts.arcade_contracts import GameSource

from app.core.runtime import runtime
from app.models.database.runner_models import Runner


# IMPLEMENTED: find_runner
async def find_runner(source: GameSource, platform: str) -> Runner | None:
    """Returns the enabled runner that starts games of the given source and platform, or None when there is none. For example, the source "repack" and the platform "win" give the Proton runner.

    `source` is how the game came into the library, from the Library API's game record. `platform` is the game's universal platform slug, which for a PC game says what the game was built for, e.g. "win".
    """

    return await runtime.runners.find_one(
        {"sources": source, "platforms": platform, "is_enabled": True}
    )
