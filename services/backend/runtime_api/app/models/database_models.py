"""MongoDB documents owned by the Runtime API: emulators, tools, firmware, runtimes, sessions and the command queue.

RomM keeps its emulators in config.yml, because its streaming containers come
with the emulators already installed (docs/romm-reference.md). Gamer has to
deliver each emulator to the runtime host through the session WebDAV, built for
the host's OS and CPU, so emulators and tools are database records with packages.
What RomM's config does carry is reused here: capabilities per platform
(handler/streaming/capabilities.py), the libretro core per platform, and the
display label.

The session WebDAV exposes a chosen release as /emulators/<emulator>/<version>/
or /tools/<tool>/<version>/, holding the package for the session's runtime host.

Collections:
    emulators       Emulator
    tools           Tool
    firmware_files  FirmwareFile
    runtimes        Runtime
    sessions        Session
    commands        Command
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from gamer_shared.contracts.runtime_contracts import (
    CommandKind,
    CommandStatus,
    HostArch,
    HostOS,
    SessionConfigurations,
    SessionStatus,
    ToolSelection,
)
from pydantic import BaseModel, ConfigDict, Field

# --- shared types ---

# "run_from_cache": a single executable or AppImage that runs straight from the
# rclone cache after a script reads it fully. "extract": an archive that a script
# pre-caches, extracts to local disk, and then drops from the cache with
# vfs/forget, which suits packages of many small files.
PackageInstall = Literal["run_from_cache", "extract"]

# How a save travels, as Sigil packs it (RomM SaveShape). Mirrors the Saves API's type.
SaveShape = Literal["single", "multi", "folder"]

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


# --- emulators ---


class FirmwareRequirement(BaseModel):
    """A BIOS, firmware or key file that an emulator needs for a platform.

    The user provides these files (FirmwareFile); the session WebDAV serves
    them under /firmware/<platform>/. RomM verifies firmware by hash the same
    way (models/firmware.py, is_verified).
    """

    file_name: str
    # Hashes of known-good dumps. A user file matching none is still served, but flagged as unverified.
    known_sha1: list[str] = []
    required: bool = True


class EmulatorCapabilities(BaseModel):
    """What an emulator can do for one platform (RomM: PlatformCapabilities)."""

    save_shape: SaveShape
    # Saves live on a memory card shared by every game (a Saves API slot with scope "emulator").
    uses_memory_card: bool = False
    # The emulator has save states, as melonDS, mGBA, Dolphin and PPSSPP do, so
    # it can play a state slot. The session tree serves the slot's state in the
    # emulator's state folder. When the release's launch arguments have
    # no {state}, the Session Builder tells the user to load the state from the
    # emulator's menu, as melonDS needs.
    supports_states: bool = False
    supports_disc_swap: bool = False
    # Whether the emulator closes its save file after writing. rclone uploads a
    # file only after close, so an emulator that keeps its save open uploads
    # nothing until it exits (docs/runtime-architecture.md, Saves).
    closes_saves_after_write: bool
    # How long a save file must be left untouched before rclone uploads it, the
    # mount's --vfs-write-back. Each new write restarts the wait, so a long
    # delay stops a platform that rewrites a large save every few seconds from
    # uploading all session. The session-end flush uploads whatever is pending.
    save_upload_delay_seconds: int = 300
    # The emulator draws two screens, as the DS and 3DS do.
    dual_screen: bool = False


class PlatformSupport(BaseModel):
    """One platform an emulator runs, and how."""

    # A universal platform slug shared with the Library, Games and Saves APIs, e.g. "nds".
    platform: str
    # The libretro core for this platform, when the emulator is RetroArch.
    core: str | None = None
    capabilities: EmulatorCapabilities
    firmware: list[FirmwareRequirement] = []


class Emulator(MongoDocument):
    """An emulator Gamer can deliver to runtime hosts. `id` is its slug, e.g. "melonds"."""

    name: str
    homepage: str | None = None
    platforms: list[PlatformSupport]
    releases: list[Release]
    # The release a new session gets unless the user picks another one.
    default_version: str
    # The emulator's name in Sigil, when Sigil knows its save layout.
    sigil_emulator: str | None = None
    # The format of the config files that the Configurations Route generates.
    config_format: Literal["ini", "json", "xml", "yaml", "toml", "cfg"]
    is_enabled: bool = True


# --- firmware ---


class FirmwareFile(MongoDocument):
    """A BIOS, firmware or key file that a user uploaded for a platform.

    The Runtime API owns firmware because only emulators need it. The Library
    API holds what a user takes to other devices, which is games, and firmware
    is not that. A file is verified when its sha1 is in the known_sha1 of a
    FirmwareRequirement with the same platform and file_name.

    Unique: (user_id, platform, file_name).
    """

    user_id: str
    platform: str
    # The name emulators look for, matching FirmwareRequirement.file_name, e.g. "bios7.bin".
    file_name: str
    storage_file_id: str
    size_bytes: int
    sha1: str


# --- tools ---

# When a tool runs relative to the emulator.
# "before_launch": prepares something and exits, e.g. applies a patch.
# "wraps_emulator": changes how the emulator process starts, e.g. libfaketime
# through LD_PRELOAD or DYLD_INSERT_LIBRARIES.
# "alongside": its own process for the length of the session, e.g. an overlay.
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
    host_os: list[HostOS]
    # Empty means every emulator or every platform.
    emulators: list[str] = []
    platforms: list[str] = []
    # JSON Schema for the options the user sets in Tools Selection. For example,
    # timekeeper's options choose whether to use the save slot's fake time.
    options_schema: dict[str, Any] = {}
    is_enabled: bool = True


# --- runtimes, sessions and commands ---


class Runtime(MongoDocument):
    """A machine of the user's that runs the Runtime Agent and plays games.

    Whether the runtime is online is not stored. It is worked out from `last_seen_at`, which every claim call updates.
    """

    user_id: str
    name: str
    os: HostOS
    arch: HostArch
    # Both are None until the agent has asked for work once.
    agent_version: str | None = None
    last_seen_at: datetime | None = None


class Session(MongoDocument):
    """One play session on a runtime: what the user chose in the Session Builder, and how far the session has got.

    The session's start time is `created_at`. The session WebDAV tree is not stored. The WebDAV Route works it out from the choices here.

    Index: (user_id, status).
    """

    user_id: str
    runtime_id: str
    # Library API game IDs. The first is the game launched.
    game_ids: list[str]
    platform: str
    emulator_id: str
    # The release that was chosen when the session started, never None.
    emulator_version: str
    # The Saves API slot this session holds checked out until its save is finalized.
    save_slot_id: str
    tools: list[ToolSelection] = []
    # The request's choices with every omitted kind already replaced by the user's default at start, so changing a default later does not change this session.
    configurations: SessionConfigurations = Field(default_factory=SessionConfigurations)
    status: SessionStatus = "starting"
    # Which command failed and the end of its log, when status is "failed".
    error: str | None = None
    ended_at: datetime | None = None


class Command(MongoDocument):
    """One signed script for a Runtime Agent to run, in the command queue.

    The queue is the source of truth, and a Redis nudge only tells the agent to ask. The signature is not stored. It is made at each claim, so that its expiry counts from the claim.

    Index: (runtime_id, status), (session_id, created_at).
    """

    runtime_id: str
    # None for a command that belongs to no session.
    session_id: str | None = None
    kind: CommandKind
    # The whole Python file. The values this command needs, such as paths and the launch arguments, are written into it, so the signature covers them.
    script: str
    # IDs of the commands that must succeed before this one is released.
    depends_on: list[str] = []
    status: CommandStatus = "queued"
    # The server wants a claimed command's script killed. The agent learns of it from its next claim call.
    cancel_requested: bool = False
    # The script's latest progress marker and its last result marker.
    progress: dict[str, Any] | None = None
    result: dict[str, Any] | None = None
    exit_code: int | None = None
    log_tail: str = ""
    claimed_at: datetime | None = None
    finished_at: datetime | None = None
