"""Types shared by the Arcade API's database models: the stored document base, and the releases that both emulators and tools have.

The session WebDAV exposes a chosen release as /emulators/<emulator>/<version>/ or /tools/<tool>/<version>/, holding the package for the session's arcade.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from gamer_shared.contracts.arcade_contracts import HostArch, HostOS
from pydantic import BaseModel, Field

# "run_from_cache": a single executable or AppImage that runs straight from the
# rclone cache after a script reads it fully. "extract": an archive that a script
# pre-caches, extracts to local disk, and then drops from the cache with
# vfs/forget, which suits packages of many small files.
PackageInstall = Literal["run_from_cache", "extract"]

# How the stop command ends a process so that it writes unsaved data first.
# "signal": SIGTERM on Linux and macOS, a close request on Windows.
# "close_window": close the main window, for programs that lose data on a signal.
StopMethod = Literal["signal", "close_window"]

# Words the launch script adds to a command line together, e.g. ["-s", "{state}"].
ArgumentGroup = list[str]


class FilePlacement(BaseModel):
    """A file from a release's package that must sit at a fixed path inside the
    emulator's own directories before launch, as a 3GX plugin must.

    PokeReader's placement is source "default.3gx" and destination
    "{user_dir}/sdmc/luma/plugins/default.3gx". The WebDAV Route serves the
    file at the destination, so nothing is copied. An emulator setting the
    tool needs, such as Azahar's 3GX plugin loader, is left to the user.
    """

    # Relative to the package root or the extracted directory.
    source: str
    # A template with the launch placeholders, plus {user_dir} (the emulator's
    # user directory, /users/<emulator>/ on the mount, holding sdmc/ and nand/
    # for Azahar) and {title_id} (the game's title ID, for a plugin that loads
    # in one game only).
    destination: str
    # The emulators this placement applies to. Empty means every emulator the
    # tool supports, which suits Citra and Azahar because they share sdmc/luma/.
    emulators: list[str] = []


class MongoDocument(BaseModel):
    """A stored document. `id` is a field of the document under a unique index, as in `gamer_shared.database.MongoCollection`, which stores a model's `model_dump()` and never reads MongoDB's own `_id` back."""

    id: str
    created_at: datetime
    updated_at: datetime


class LaunchSpec(BaseModel):
    """How a launch script runs a release's executable.

    Arguments and environment values are templates with placeholders that the
    signed launch script fills in from the session:
    {rom} (the game, or an .m3u playlist for a multi-disc game), {state} (the
    state file of a state slot), {core} (the libretro core), {config_dir},
    {save_dir}, {firmware_dir}, and {package_dir} (where the package is cached
    or extracted). The script passes the words straight to the process, never
    through a shell, so a value such as a slot name stays one argument.
    """

    # Each group is dropped whole when one of its placeholders has no value in
    # the session. For Dolphin, [["-u", "{config_dir}"], ["-e", "{rom}"],
    # ["-s", "{state}"]] drops "-s {state}" when no state is loaded.
    arguments: list[ArgumentGroup] = []
    # Set for the process, with the same placeholders. A variable is dropped
    # when its placeholder has no value, as FAKETIME is without a fake time.
    environment: dict[str, str] = {}
    # Arguments for a run of the same executable before the launch, every
    # session because arcades start clean. For RPCS3, the firmware install
    # [["--installfw", "{firmware_dir}/PS3UPDAT.PUP"]]. Empty means no setup run.
    setup_arguments: list[ArgumentGroup] = []
    stop: StopMethod = "signal"


class ReleasePackage(BaseModel):
    """A release built for one OS and CPU, held by the Storage API."""

    os: HostOS
    arch: HostArch
    storage_file_id: str
    size_bytes: int
    sha256: str
    install: PackageInstall
    # What to run, relative to the package root or the extracted directory,
    # e.g. "melonDS.exe" or "Azahar.app/Contents/MacOS/azahar".
    executable: str
    # Replaces the release's launch on this host. None means the release's
    # launch applies. libfaketime needs it, because Linux preloads it with
    # LD_PRELOAD and macOS with DYLD_INSERT_LIBRARIES.
    launch: LaunchSpec | None = None


class Release(BaseModel):
    """One version of an emulator or tool, with a package per host it supports.

    The launch lives on the release because flags change between versions,
    and a save state only loads in the version that wrote it.
    """

    version: str
    released_at: datetime | None = None
    packages: list[ReleasePackage]
    launch: LaunchSpec = Field(default_factory=LaunchSpec)
    # Package files that must sit inside the emulator's directories. Empty for
    # most emulators and tools. The paths can change between versions.
    placements: list[FilePlacement] = []


# A kind of file that an action hands to the server by writing it into /outputs/<type>/ on the session mount. Each type has one API that owns its files.
# "captures": screenshots and video clips of play, owned by the Saves API (Capture).
OutputType = Literal["captures"]


class Action(BaseModel):
    """Something the user can start during play, from a hotkey or from a button in the web app. Emulators and tools both have actions, and every action is carried out on the arcade, so it works whichever client plays the stream.

    An action is carried out in one of two ways, chosen by `key`. An emulator's action is a key the emulator already listens to: mGBA's "save_state" is F5, which Gamer writes into mGBA's config, and F5 is pressed on the host. A tool's action is a script: the recorder tool's "save_replay" with the parameters {"seconds": 30}.

    A hotkey starts an action on the host directly, with no request to the server. A button in the web app starts it through the Session Route, as an "action" command.

    Action names are shared across emulators, such as "save_state", "load_state", "fast_forward", "screenshot" and "swap_screens", so one hotkeys configuration works with every emulator.
    """

    # What a request or a hotkey names, e.g. "save_replay".
    name: str
    # What the web app shows, e.g. "Save the last 30 seconds".
    title: str
    # The key pressed on the host to carry out the action, e.g. "F5". The configure command writes the same key into the emulator's config, and the user cannot change it. None means the action is a script.
    key: str | None = None
    # JSON Schema for the parameters of a script action. Empty means the action takes none. A key action takes none.
    parameters_schema: dict[str, Any] = {}
    # Where the action's files go, when it makes any. None means it uploads nothing. An emulator's "screenshot" writes into /outputs/captures/, because the configure command points the emulator's screenshot folder there.
    output: OutputType | None = None
    # The platforms the action exists on. Empty means every platform the emulator or tool supports. "swap_screens" is only on "nds" and "3ds".
    platforms: list[str] = []
