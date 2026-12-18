"""Emulators and the firmware files they need.

RomM keeps its emulators in config.yml, because its streaming containers come with the emulators already installed (docs/romm-reference.md). Gamer has to deliver each emulator to the arcade through the session WebDAV, built for the host's OS and CPU, so emulators are database records with packages. What RomM's config does carry is reused here: capabilities per platform (handler/streaming/capabilities.py), the libretro core per platform, and the display label.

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
    # nothing until it exits (docs/arcade-architecture.md, Saves).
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
    # This emulator is Gamer's default for the platform, and one emulator is for each platform. A save of a game that a session serves but does not launch is placed where the default emulator of the game's platform expects it, so the save's path does not depend on which emulator the session runs.
    is_default: bool = False
    capabilities: EmulatorCapabilities


class Emulator(MongoDocument):
    """An emulator Gamer can deliver to arcades. `id` is its slug, e.g. "melonds"."""

    name: str
    homepage: str | None = None
    platforms: list[PlatformSupport]
    releases: list[Release]
    # The release a new session gets unless the user picks another one.
    default_version: str
    # The emulator's profile in RetroBIOS, e.g. "melonds", which says which firmware files the emulator needs on each platform. None: the emulator needs no firmware.
    retrobios_emulator: str | None = None
    # The emulator's name in Sigil, when Sigil knows its save layout.
    sigil_emulator: str | None = None
    # The format of the config files that the Configurations Route generates.
    config_format: Literal["ini", "json", "xml", "yaml", "toml", "cfg"]
    # What the user can ask the emulator to do during play. Each is a key that Gamer fixes in the emulator's config, such as F5 for "save_state", and that is pressed on the arcade.
    actions: list[Action] = []
    is_enabled: bool = True


# --- firmware ---


class FirmwareFile(MongoDocument):
    """A BIOS, firmware or key file that a user uploaded for a platform.

    The Arcade API owns firmware because only emulators need it. The Library API holds what a user takes to other devices, which is games, and firmware is not that. The file is identified with RetroBIOS's data once, at upload (`identify_firmware`), and the result is stored here. The session WebDAV serves the file under /firmware/<platform>/.

    Unique: (user_id, platform, file_name).
    """

    user_id: str
    platform: str
    # The name emulators look for, e.g. "bios7.bin".
    file_name: str
    storage_file_id: str
    size_bytes: int
    sha1: str
    md5: str
    # Some RetroBIOS emulator profiles check a file by its CRC-32 and size only.
    crc32: str
    # The names of the RetroBIOS firmware entries whose known-good hashes the file matches. Empty when RetroBIOS does not know the content. Such a file is still served, and is shown as unverified.
    known_as: list[str] = []
    # The release of the RetroBIOS dataset that the file was identified with.
    retrobios_version: str
