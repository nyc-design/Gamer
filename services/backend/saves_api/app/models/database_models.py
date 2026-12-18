"""MongoDB documents owned by the Saves API.

The design follows RomM's save channels and snapshots (docs/romm-reference.md).
A save slot is one playthrough that points at its current version, and a version
is an immutable checkpoint with a parent. Gamer differs from RomM in one way that
removes most of RomM's conflict handling. An arcade writes to a slot only while
its session holds the slot's checkout, so two writers never race and versions
never branch.

Saves reach this API through the Arcade API's session WebDAV. The WebDAV tree
serves a checked-out slot at the path where the session's emulator reads its
saves, so nothing on the arcade moves a save. During play each file that
rclone uploads is recorded as a working file of the checkout. At session end,
after the flush command confirms that rclone uploaded everything it had queued,
finalizing runs Sigil over the working files and turns them into one version.

Each version with content references one Sigil unit. Sigil packs a save that spans
several files or a folder into one zip, and stores it in the emulator-neutral
form when Sigil defines one for the platform. When a session checks a slot out,
the WebDAV Route serves the unit unpacked into the layout the session's
emulator expects, so a neutral save follows the user from one emulator to another.

A slot holds either in-game saves or emulator save states, fixed when the slot
is created (SaveKind), and every version of the slot is that kind. A session
loads the slot's current version: a save slot boots the game, which reads the
save, and a state slot serves its state for the emulator to load. Finalizing
considers only files of the slot's kind, so the session can never switch the
slot to the other kind. This differs from RomM, which keeps states in a bank
beside each save.

The session tree has the emulator's save folder and its state folder at the
emulator's own paths, so the Saves API tells the two kinds apart by folder.
Files of the other kind are still accepted as working files during the
session, so the user can turn one into a new slot from the web app while
playing. Finalizing deletes the ones the user did not keep. When a state
slot's session wrote several state files, the newest is the new version.

Gamer supports states on every emulator that has them. A state slot serves its
current state in the emulator's state folder as a file named after the slot,
for example "Before Elite Four.state", instead of the emulator's numbered slot
files. A new state therefore never overwrites it unless the user loads it and
saves over it.
Where the emulator can start from a state file (its release's launch
arguments use {state}), the launch script passes it. Otherwise the user loads
it from the emulator's load-from-file menu. A state slot serves no in-game
save, so a user who has not loaded the state sees a fresh game and knows to
load it. A shared memory card slot can still show in-game saves, which is the
one exception. States only load in the emulator version that wrote them, so
the session launches the version's emulator_version.

Collections:
    save_slots          SaveSlot
    save_versions       SaveVersion
    save_working_files  SaveWorkingFile
    captures            Capture
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal, Self

from gamer_shared.contracts.saves_contracts import FakeTime, SaveVersionSource
from pydantic import BaseModel, ConfigDict, Field, model_validator

# --- shared types ---

# "game": the slot holds one game's saves, like a RomM channel.
# "emulator": the slot is a memory card shared by every game one emulator runs,
# like RomM's MemoryCard. PS2 and GameCube cards hold many games' saves, so a
# Dolphin card serves both GameCube and Wii games.
SaveScope = Literal["game", "emulator"]

# How a save travels, as Sigil packs it (RomM SaveShape): one file, several
# files, or a whole directory.
SaveShape = Literal["single", "multi", "folder"]

# A state is always "native".
# "neutral": Sigil's emulator-independent form, defined for cartridge-style
# platforms such as GB, GBA, N64, DS and Saturn, e.g. "save.sram" plus "clock.rtc".
# "native": the files exactly as the emulator wrote them, for platforms with no
# neutral form, e.g. a PS2 memory card or a Switch save folder (RomM SaveFormat).
SaveFormat = Literal["neutral", "native"]


# What a slot holds, fixed for its lifetime.
# "save": the game's own save data, written when the player saves in game.
# "state": an emulator snapshot of the whole machine. It loads only in the
# emulator that wrote it, usually the same version, so Sigil never converts it.
SaveKind = Literal["save", "state"]


class MongoDocument(BaseModel):
    """A stored document. `id` is a field of the document under a unique index, as in `gamer_shared.database.MongoCollection`, which stores a model's `model_dump()` and never reads MongoDB's own `_id` back."""

    id: str
    created_at: datetime
    updated_at: datetime


class SaveUnit(BaseModel):
    """A save as Sigil packs it: one file, or one zip holding several files or a folder."""

    format: SaveFormat
    shape: SaveShape
    storage_file_id: str
    size_bytes: int = Field(ge=0)
    # Hash of the stored bytes, to check the download. Two zips of the same save
    # can differ in timestamps, so version comparisons use content_digest instead.
    sha256: str


class SaveCheckout(BaseModel):
    """The lock a session holds on a slot while it plays.

    `expires_at` is a lease that the Arcade API renews while the session is
    alive. RomM bounds container claims the same way (HOLD_CEILING_SECONDS), so a
    crashed arcade cannot hold a slot forever. When a lease expires, the working
    files are finalized as they are and the lock is released.

    The version the session started from is the slot's current_version_id. A
    checkout refuses every other write to the slot, including uploads and
    restores in the web app, so the current version cannot move until this
    session finalizes. Finalizing records it as the new version's parent, so a
    failed or bad session can always be undone by restoring that parent.
    """

    session_id: str
    arcade_id: str
    checked_out_at: datetime
    expires_at: datetime


# --- save_slots ---


class SaveSlot(MongoDocument):
    """One playthrough, or one shared memory card (RomM: Channel or MemoryCard).

    A session checks out its game slot, and also the emulator slot when the
    emulator keeps saves on a memory card shared by every game.

    Unique: (user_id, game_key, platform, name) when scope is "game", and
    (user_id, required_emulator, name) when scope is "emulator".
    """

    user_id: str
    scope: SaveScope
    kind: SaveKind
    name: str
    # Set when scope is "game". An opaque key that the caller chooses, with its
    # source in front, e.g. "igdb:1234", or "gamer:<id>" for a game no database
    # knows. The Saves API never interprets it, so it does not depend on the
    # Library API's IDs. One key covers every revision and region of a game,
    # and every platform, which is why platform is part of the unique key.
    game_key: str | None = None
    # A universal platform slug shared with the Library and Games APIs, as RomM
    # names platforms (utils/platform_slugs.py), e.g. "nds", "ngc", "switch".
    platform: str
    model_config = ConfigDict(extra="forbid")

    required_emulator: str | None = None
    current_version_id: str = Field(min_length=1)
    checkout: SaveCheckout | None = None
    total_play_time_seconds: int = Field(default=0, ge=0)
    last_played_at: datetime | None = None
    # Owner-only annotations, as in RomM: favourites sort first, and tags tell
    # runs apart where a name and a date cannot (a route, a seed, a challenge).
    is_favorite: bool = False
    tags: list[str] = []

    @model_validator(mode="after")
    def check_emulator(self) -> Self:
        """Keep emulator compatibility independent of the writer of the current version."""
        if (
            self.scope == "emulator" or self.kind == "state"
        ) and not self.required_emulator:
            raise ValueError("Shared cards and states require an emulator")
        return self


# --- save_versions ---


class SaveVersion(MongoDocument):
    """An immutable checkpoint of a slot (RomM: Snapshot).

    Index: (slot_id, created_at) for history, newest first.
    """

    model_config = ConfigDict(extra="forbid")

    slot_id: str
    parent_version_id: str | None = None
    source: SaveVersionSource
    session_id: str | None = None
    emulator: str | None = None
    emulator_version: str | None = None
    # The libretro core that wrote it, when the emulator is RetroArch.
    core: str | None = None
    unit: SaveUnit | None = None
    # SHA-256 over the unit's member files (each path and its content, sorted by
    # path), not over the zip's bytes, so two identical saves always match.
    content_digest: str | None = None
    # Sigil ignores clock and scratch data when checking for game progress.
    identity_hash: str | None = None
    fake_time: FakeTime | None = None
    session_play_time_seconds: int = Field(default=0, ge=0)
    # Only retention metadata changes. Deleted versions keep their parent and file metadata.
    is_pinned: bool = False
    deleted_at: datetime | None = None

    @model_validator(mode="after")
    def check_checkpoint(self) -> Self:
        """Reject incomplete file references and invalid empty checkpoints."""
        if (self.unit is None) != (self.content_digest is None):
            raise ValueError("Save unit and digest must be present together")
        if self.source == "initial" and (
            self.unit is not None or self.parent_version_id is not None
        ):
            raise ValueError("The initial version is empty and has no parent")
        if self.unit is None and (
            self.source in {"session", "upload"} or self.identity_hash is not None
        ):
            raise ValueError("Saved content requires a save unit")
        if self.deleted_at is not None and self.is_pinned:
            raise ValueError("A deleted version cannot be pinned")
        return self


# --- save_working_files ---


class SaveWorkingFile(MongoDocument):
    """The latest content of one path in a checked-out slot, written during a session.

    rclone uploads a file after it is closed. Emulators often write a temporary
    file and rename it over the save, so the WebDAV Route records a MOVE as a
    delete of the source path and a write of the target path. While the session
    runs, a WebDAV GET in the slot's save or state folder serves the working
    file if there is one, and the current version's file otherwise. Finalizing
    deletes the session's rows.

    Unique: (session_id, path).
    """

    slot_id: str
    session_id: str
    # The file's path in the session's WebDAV tree, inside the save or state folder.
    path: str
    # None when the latest operation on the path was a delete.
    storage_file_id: str | None
    size_bytes: int = 0
    sha256: str | None = None
    written_at: datetime


# What a capture is. "screenshot": one picture. "video": a clip, such as the last 30 seconds of play.
CaptureKind = Literal["screenshot", "video"]


class Capture(MongoDocument):
    """A screenshot or video clip of play, made by a tool during a session.

    Captures belong to the Saves API because they are of one playthrough, which is a save slot, and not only of a game. The game is the slot's game_key. A tool writes the file into /outputs/captures/ on the session mount, rclone uploads it, and the Arcade API's WebDAV Route hands it here. A capture is kept when its session's save is finalized, and when the slot is later played again.

    Index: (user_id, slot_id, created_at).
    """

    user_id: str
    slot_id: str
    session_id: str
    kind: CaptureKind
    # The name the tool gave the file, e.g. "clip-0001.mp4".
    file_name: str
    storage_file_id: str
    size_bytes: int
    # None for a screenshot.
    duration_seconds: float | None = None
