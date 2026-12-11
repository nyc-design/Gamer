"""MongoDB documents owned by the Saves API.

The design follows RomM's save channels and snapshots (docs/romm-reference.md).
A save slot is one playthrough that points at its current version, and a version
is an immutable checkpoint with a parent. Gamer differs from RomM in one way that
removes most of RomM's conflict handling. A runtime writes to a slot only while
its session holds the slot's checkout, so two writers never race and versions
never branch.

Saves reach this API through the Runtime API's session WebDAV. During play each
file that rclone uploads is recorded as a working file of the checkout. At
session end, after the flush command confirms that rclone uploaded everything,
finalizing runs Sigil over the working files and turns them into one version.

Collections:
    save_slots          SaveSlot
    save_versions       SaveVersion
    save_working_files  SaveWorkingFile
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

# --- shared types ---

# "game": the slot holds one game's saves, like a RomM channel.
# "emulator": the slot is a memory card shared by every game one emulator runs,
# like RomM's MemoryCard. PS2 and GameCube cards hold many games' saves, so a
# Dolphin card serves both GameCube and Wii games.
SaveScope = Literal["game", "emulator"]

# How a save travels, as Sigil packs it (RomM SaveShape): one file, several
# files, or a whole directory.
SaveShape = Literal["single", "multi", "folder"]

# "save": in-game save data. "state": an emulator save state, which only the same
# emulator (and usually the same version) can load.
SaveFileKind = Literal["save", "state"]

# "session": finalized from a session's working files. "upload": the user
# uploaded it in the web app. "restore": the user made an older version current
# again, which copies it as a new version so history stays linear.
SaveVersionSource = Literal["session", "upload", "restore"]


class MongoDocument(BaseModel):
    """A stored document whose `id` is MongoDB's `_id`."""

    model_config = ConfigDict(populate_by_name=True)

    id: str = Field(alias="_id")
    created_at: datetime
    updated_at: datetime


class StoredFile(BaseModel):
    """One file held by the Storage API, as a save version or working file refers to it."""

    # Path inside the slot directory, e.g. "pokemon-black.sav" or "states/slot1.ss0".
    path: str
    kind: SaveFileKind = "save"
    storage_file_id: str
    size_bytes: int
    sha256: str


class FakeTime(BaseModel):
    """The in-game clock of a playthrough, for games such as Pokémon that read the real-time clock.

    This is Gamer-only; RomM has no clock spoofing. A session starts the clock at
    `epoch + accumulated_seconds`, and session end adds the session's play time.
    """

    epoch: datetime
    accumulated_seconds: int = 0


class SaveCheckout(BaseModel):
    """The lock a session holds on a slot while it plays.

    `expires_at` is a lease that the Runtime API renews while the session is
    alive. RomM bounds container claims the same way (HOLD_CEILING_SECONDS), so a
    crashed runtime cannot hold a slot forever. When a lease expires, the working
    files are finalized as they are and the lock is released.
    """

    session_id: str
    runtime_id: str
    # The version the session started from; finalizing records it as the parent.
    base_version_id: str | None
    checked_out_at: datetime
    expires_at: datetime


# --- save_slots ---


class SaveSlot(MongoDocument):
    """One playthrough, or one shared memory card (RomM: Channel or MemoryCard).

    Unique: (user_id, game_id, name) when scope is "game", and
    (user_id, emulator, name) when scope is "emulator".
    """

    user_id: str
    scope: SaveScope
    name: str
    # Set when scope is "game".
    game_id: str | None = None
    # The game file the slot belongs to. A save made with one region or revision
    # may not load in another, so RomM pins a channel to its target file too.
    game_file_sha1: str | None = None
    # A universal platform slug shared with the Library and Games APIs, as RomM
    # names platforms (utils/platform_slugs.py), e.g. "nds", "ngc", "switch".
    platform: str
    # Required when scope is "emulator". For a game slot, the emulator that wrote
    # the current version, so Session Builder can warn before switching.
    emulator: str | None = None
    current_version_id: str | None = None
    checkout: SaveCheckout | None = None
    fake_time: FakeTime | None = None
    play_time_seconds: int = 0
    last_played_at: datetime | None = None
    # Owner-only annotations, as in RomM: favourites sort first, and labels tell
    # runs apart where a name and a date cannot (a route, a seed, a challenge).
    is_favorite: bool = False
    labels: list[str] = []


# --- save_versions ---


class SaveVersion(MongoDocument):
    """An immutable checkpoint of a slot (RomM: Snapshot).

    Index: (slot_id, created_at) for history, newest first.
    """

    slot_id: str
    user_id: str
    parent_version_id: str | None
    source: SaveVersionSource
    session_id: str | None = None
    emulator: str | None = None
    emulator_version: str | None = None
    # The libretro core that wrote it, when the emulator is RetroArch.
    core: str | None = None
    shape: SaveShape | None = None
    # The files exactly as the emulator wrote them.
    native_files: list[StoredFile]
    # Sigil's emulator-neutral form of the save, which any emulator Sigil knows
    # can be given. None when Sigil has no rule for the platform.
    neutral_file: StoredFile | None = None
    # SHA-256 over every native file, sorted by path.
    digest: str
    # Sigil's hash of the save without its clock (and, on Pokémon carts, its
    # scratch RAM). Finalizing skips a new version when it equals the parent's,
    # because the session made no progress. RomM answers "unchanged" the same way.
    identity_hash: str | None = None
    # The slot's clock and the session's play time when this version was made.
    fake_time: FakeTime | None = None
    play_time_seconds: int = 0
    # A pinned version is never pruned (RomM: SnapshotPin).
    is_pinned: bool = False


# --- save_working_files ---


class SaveWorkingFile(MongoDocument):
    """The latest content of one path in a checked-out slot, written during a session.

    rclone uploads a file after it is closed. Emulators often write a temporary
    file and rename it over the save, so the WebDAV Route records a MOVE as a
    delete of the source path and a write of the target path. While the session
    runs, a WebDAV GET under /saves serves the working file if there is one, and
    the current version's file otherwise. Finalizing deletes the session's rows.

    Unique: (session_id, path).
    """

    slot_id: str
    session_id: str
    path: str
    kind: SaveFileKind = "save"
    # None when the latest operation on the path was a delete.
    storage_file_id: str | None
    size_bytes: int = 0
    sha256: str | None = None
    written_at: datetime
