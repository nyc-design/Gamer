"""MongoDB documents owned by the Saves API.

The design follows RomM's save channels and snapshots (docs/romm-reference.md).
A save slot is one playthrough of one game that points at its current version,
and a version is an immutable checkpoint with a parent. Gamer differs from RomM
in one way that removes most of RomM's conflict handling. A client changes a
slot under a lease, so two writers do not normally race.

A client checks a slot out and receives a lease and the current version as a
Sigil binary. It adds each new save as a version with the lease's ID, and then
releases the lease. A lease that is not released ends after SAVE_LEASE_SECONDS,
and another client can then check the slot out. A version added under the ended
lease still becomes current when the slot's current version is the one the
lease started from. Otherwise the version becomes a branch, listed in the
slot's branch_version_ids, and the user decides whether it becomes current.

Each version with content references one Sigil unit. Sigil packs a save that spans
several files or a folder into one zip, and stores it in the emulator-neutral
form when Sigil defines one for the platform, so a neutral save follows the user
from one emulator to another.

A slot holds either in-game saves or emulator save states, fixed when the slot
is created (SaveKind), and every version of the slot is that kind. This differs
from RomM, which keeps states in a bank beside each save. A state loads only in
the emulator that wrote it, usually the same version, so a state slot names its
required_emulator and each version records its emulator_version.

The user can make any live version of a slot current again. The versions made
after it stay in the history, so the history can branch, and parent_version_id
says where each version came from.

A version's record is never removed while its slot exists. Pruning deletes the
stored file of an old version and sets deleted_at on the record, so the history
stays complete after the file is gone. Deleting a slot removes all of its
versions.

Collections:
    save_slots          SaveSlot
    save_versions       SaveVersion
    save_leases         SaveLease
    captures            Capture
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal, Self

from gamer_shared.contracts.saves_contracts import FakeTime, SaveVersionSource
from pydantic import BaseModel, ConfigDict, Field, model_validator

# --- shared types ---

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


class SlotLock(BaseModel):
    """The lease that currently holds a slot, kept on the slot so that taking the lock is one atomic write.

    The lock holds until `expires_at` or until the lease is released, which
    clears it. RomM bounds container claims the same way (HOLD_CEILING_SECONDS),
    so a crashed client cannot hold a slot forever. While the lock holds, the
    slot cannot be checked out, changed or deleted, and only its lease can add
    versions.
    """

    lease_id: str
    expires_at: datetime


# --- save_slots ---


class SaveSlot(MongoDocument):
    """One playthrough of one game (RomM: Channel).

    Unique: (user_id, game_key, platform, name).
    """

    model_config = ConfigDict(extra="forbid")

    user_id: str
    kind: SaveKind
    name: str
    # An opaque key that the caller chooses, with its source in front, e.g.
    # "igdb:1234", or "gamer:<id>" for a game no database knows. The Saves API
    # never interprets it, so it does not depend on the Library API's IDs. One
    # key covers every revision and region of a game, and every platform, which
    # is why platform is part of the unique key.
    game_key: str = Field(min_length=1)
    # A universal platform slug shared with the Library and Games APIs, as RomM
    # names platforms (utils/platform_slugs.py), e.g. "nds", "ngc", "switch".
    platform: str
    # The only emulator the slot works in. Always set for a state slot.
    required_emulator: str | None = None
    current_version_id: str = Field(min_length=1)
    # The newest version of each branch. A branch is a lineage: following `parent_version_id` back from the listed version gives the branch's history. So a version added on top of a listed version replaces it in the list. A version that was current and is an ancestor of the new current version is not listed, because the lineage of the new current version includes it. When the user makes a version current that does not descend from the version that was current, the version that was current is listed, because its line is now a branch. A listed version leaves the list when the user makes it current or ends its branch.
    branch_version_ids: list[str] = []
    lock: SlotLock | None = None
    total_play_time_seconds: int = Field(default=0, ge=0)
    last_played_at: datetime | None = None
    # Owner-only annotations, as in RomM: favourites sort first, and tags tell
    # runs apart where a name and a date cannot (a route, a seed, a challenge).
    is_favorite: bool = False
    tags: list[str] = []

    @model_validator(mode="after")
    def check_emulator(self) -> Self:
        """Keep emulator compatibility independent of the writer of the current version."""
        if self.kind == "state" and not self.required_emulator:
            raise ValueError("State slots require an emulator")
        return self


# --- save_leases ---


class SaveLease(MongoDocument):
    """One checkout of a slot. `id` is the lease ID the client receives.

    Index: (slot_id, created_at).

    The record outlives the lock on the slot, because a client can add a
    version after its lease has ended. `starting_version_id` then decides the
    outcome. The new version becomes current when the slot's current version is
    still `starting_version_id`, and a branch otherwise. Each version added
    under the lease has the previous one as its parent, starting from
    `starting_version_id`. A lease's record is removed with its slot.
    """

    model_config = ConfigDict(extra="forbid")

    slot_id: str
    user_id: str
    session_id: str | None = None
    # The slot's current version when the slot was checked out. Advanced to each version the lease makes current, so the lease's next version can also become current.
    starting_version_id: str
    expires_at: datetime
    # Set by release_save_slot. None while the lease runs, and for a lease that ended by time.
    released_at: datetime | None = None


# --- save_versions ---


class SaveVersion(MongoDocument):
    """An immutable checkpoint of a slot (RomM: Snapshot).

    Index: (slot_id, created_at) for history, newest first.

    The record outlives its file. Pruning sets deleted_at and deletes the stored
    file, and `unit` then describes the file that is gone. Only deleting the
    slot removes the record.
    """

    model_config = ConfigDict(extra="forbid")

    slot_id: str
    parent_version_id: str | None = None
    source: SaveVersionSource
    session_id: str | None = None
    # The lease the version was added under. None for a slot's first version.
    lease_id: str | None = None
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
    # Only is_pinned and deleted_at ever change. Pruning never deletes the file of a pinned version.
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
            self.source in {"session", "upload", "copy"}
            or self.identity_hash is not None
        ):
            raise ValueError("Saved content requires a save unit")
        if self.deleted_at is not None and self.is_pinned:
            raise ValueError("A deleted version cannot be pinned")
        return self


# --- captures ---


# What a capture is. "screenshot": one picture. "video": a clip, such as the last 30 seconds of play.
CaptureKind = Literal["screenshot", "video"]


class Capture(MongoDocument):
    """A screenshot or video clip of play, made by a tool during a session.

    Captures belong to the Saves API because they are of one playthrough, which is a save slot, and not only of a game. The game is the slot's game_key. A tool writes the file into /outputs/captures/ on the session mount, rclone uploads it, and the Arcade API's WebDAV Route hands it here. A capture is kept whether or not its session added a save version, and when the slot is later played again.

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
