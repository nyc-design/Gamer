"""Emulators and the firmware files they need.

RomM keeps its emulators in config.yml, because its streaming containers come with the emulators already installed (docs/romm-reference.md). Gamer has to deliver each emulator to the runtime host through the session WebDAV, built for the host's OS and CPU, so emulators are database records with packages. What RomM's config does carry is reused here: capabilities per platform (handler/streaming/capabilities.py), the libretro core per platform, and the display label.

Collections:
    emulators       Emulator
    firmware_files  FirmwareFile
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

from app.models.database.shared_models import Action, MongoDocument, Release

# How a save travels, as Sigil packs it (RomM SaveShape). Mirrors the Saves API's type.
SaveShape = Literal["single", "multi", "folder"]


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
    # What the user can ask the emulator to do during play. Each is a key that Gamer fixes in the emulator's config, such as F5 for "save_state", and the web app presses through the stream.
    actions: list[Action] = []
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
