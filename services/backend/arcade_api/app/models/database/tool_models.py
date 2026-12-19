"""Tools that run with the emulator during a session.

A tool can offer actions for the user to start during play (Action in shared_models.py). A tool's action is a script that runs on the host, and it can hand files to the server through the session mount's /outputs/<type>/ folder.

Collections:
    tools  Tool
"""

from __future__ import annotations

from typing import Any, Literal

from gamer_shared.contracts.arcade_contracts import HostOS

from app.models.database.shared_models import Action, MongoDocument, Release

# When a tool runs relative to the emulator.
# "before_launch": prepares something and exits, e.g. applies a patch.
# "wraps_emulator": changes how the emulator process starts, e.g. libfaketime
# through LD_PRELOAD or DYLD_INSERT_LIBRARIES.
# "alongside": its own process for the length of the session, e.g. an FPS counter
# or an on-screen controller drawn over the picture.
# "loaded_by_emulator": no process runs; the emulator loads the tool's placed
# files itself, e.g. PokeReader's 3GX plugin in Azahar.
ToolTiming = Literal[
    "before_launch", "wraps_emulator", "alongside", "loaded_by_emulator"
]


class Tool(MongoDocument):
    """Something that runs with the emulator during a session. `id` is its slug, e.g. "timekeeper".

    RomM has no general tool concept. Its nearest features are ROM patching,
    shaders and RetroAchievements login, which Gamer would model as tools.
    """

    name: str
    description: str
    # A "wraps_emulator" tool's launch arguments go before the emulator's
    # command, and its environment is merged into the emulator's.
    timing: ToolTiming
    # Empty for a tool that the command scripts implement without a package.
    releases: list[Release] = []
    default_version: str | None = None
    # Matched against an arcade's `os`, which is what its sessions run on, and not against its `host_os`.
    host_os: list[HostOS]
    # The emulators and the runners the tool works with. A tool that lists neither works with every emulator and every runner. A tool that lists any works only with those, so a tool with emulators and no runners is refused in a PC game's session.
    emulators: list[str] = []
    runners: list[str] = []
    # Empty means every platform.
    platforms: list[str] = []
    # JSON Schema for the options the user sets in Tools Selection. For example,
    # timekeeper's options choose whether to use the save slot's fake time.
    options_schema: dict[str, Any] = {}
    # What the user can ask the tool to do during play. Empty for a tool that only runs.
    actions: list[Action] = []
    is_enabled: bool = True
