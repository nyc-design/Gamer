"""Tools that run with the emulator during a session.

A tool can offer actions for the user to start during play, and an action can hand files to the server through the session mount's /outputs/<type>/ folder.

Collections:
    tools  Tool
"""

from __future__ import annotations

from typing import Any, Literal

from gamer_shared.contracts.runtime_contracts import HostOS
from pydantic import BaseModel

from app.models.database.shared_models import MongoDocument, Release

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

# A kind of file that a tool hands to the server by writing it into /outputs/<type>/ on the session mount. Each type has one API that owns its files.
# "captures": screenshots and video clips of play, owned by the Saves API (Capture).
OutputType = Literal["captures"]


class ToolAction(BaseModel):
    """Something the user can ask a tool to do during a session, from the web app. For a recorder tool: "screenshot", or "save_replay" with the parameters {"seconds": 30}."""

    # What a request names, e.g. "save_replay".
    name: str
    # What the web app shows, e.g. "Save the last 30 seconds".
    title: str
    # JSON Schema for the action's parameters. Empty means the action takes none.
    parameters_schema: dict[str, Any] = {}
    # Where the action's files go, when it makes any. None means it uploads nothing.
    output: OutputType | None = None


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
    host_os: list[HostOS]
    # Empty means every emulator or every platform.
    emulators: list[str] = []
    platforms: list[str] = []
    # JSON Schema for the options the user sets in Tools Selection. For example,
    # timekeeper's options choose whether to use the save slot's fake time.
    options_schema: dict[str, Any] = {}
    # What the user can ask the tool to do during play. Empty for a tool that only runs.
    actions: list[ToolAction] = []
    is_enabled: bool = True
