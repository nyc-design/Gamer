"""Types shared by the Runtime API's database models: the stored document base, and the releases that both emulators and tools have.

The session WebDAV exposes a chosen release as /emulators/<emulator>/<version>/ or /tools/<tool>/<version>/, holding the package for the session's runtime host.
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from gamer_shared.contracts.runtime_contracts import HostArch, HostOS
from pydantic import BaseModel, ConfigDict, Field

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
    """A stored document whose `id` is MongoDB's `_id`."""

    model_config = ConfigDict(populate_by_name=True)

    id: str = Field(alias="_id")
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
    # session because runtime hosts start clean. For RPCS3, the firmware install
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
