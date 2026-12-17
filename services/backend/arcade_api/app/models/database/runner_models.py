"""Runners, which start PC games.

A PC game is not an emulator's game: it has no firmware, no RetroBIOS profile and no save states. So what starts it is a record of its own. The user does not choose a runner. `start_session` takes the runner that fits the launched game's `source` and platform (`find_runner`).

Collections:
    runners  Runner
"""

from __future__ import annotations

from gamer_shared.contracts.arcade_contracts import GameSource

from app.models.database.shared_models import Action, MongoDocument, Release


class Runner(MongoDocument):
    """What starts a PC game on an arcade. `id` is its slug, e.g. "proton" or "steam"."""

    name: str
    homepage: str | None = None
    # The sources of the games this runner starts. Proton starts "portable" and "repack" games, and Steam starts "steam" games.
    sources: list[GameSource]
    # The platforms of the games this runner starts, as universal platform slugs, e.g. ["win"]. One runner is expected for each pair of source and platform.
    platforms: list[str]
    # Empty: the runner is part of the Gamer image and nothing is delivered for it.
    releases: list[Release] = []
    # The release a session gets, which is the runner's latest. None when the runner has no releases.
    default_version: str | None = None
    # What the user can ask the runner to do during play, as for an emulator.
    actions: list[Action] = []
    is_enabled: bool = True
