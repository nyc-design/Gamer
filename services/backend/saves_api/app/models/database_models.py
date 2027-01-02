"""Database models of the Saves API, one class per MongoDB document.

Each class is one object label of the capability note and one collection of the LikeC4 model. `SlotCheckout`, `SaveUnit` and `RomFacts` are embedded in a document and have no collection.

A save version is stored as one save unit, and a save travels to and from a caller as one archive whose paths are relative to the emulator's save root. Rules 21 to 24 of `docs/api-conventions.md` describe both.

A save slot is pinned to one branch. A branch is not stored. Each save version carries a branch identifier that is written once, and the current version of a slot is the version with the highest `version_number` among the versions that carry the slot's `pinned_branch_id`. Rules 15 and 16 of `docs/api-conventions.md` describe branches and leases.

Above each field, "Written by" and "Read by" name the route functions that create or change the field and those that use it. `prune_save_versions` is the background job that frees the storage of old versions; it has no code yet.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

# What made a save version.
# "session": a session saved under its lease.
# "upload": the user uploaded a save file, to an existing slot or as the first version of a new slot.
# "restore": a copy of an older version of the same slot, which starts a new branch.
# "copy": a copy of a version of another slot, which is the first version of a new slot.
SaveVersionSource = Literal["session", "upload", "restore", "copy"]

# How a save unit is packed, as Sigil names it (RomM SaveShape).
# "single": one raw file. "multi": a flat ZIP of several files. "folder": a ZIP of the save folders.
SaveUnitShape = Literal["single", "multi", "folder"]

# Who defines the content of a save unit.
# "sigil": Sigil built it from an emulator's save files, and converts it for an emulator at checkout.
# "pc": a ZIP of a PC game's save folders, stored as it was uploaded, with `game` or `prefix` as the first folder of each path.
SaveUnitKind = Literal["sigil", "pc"]

# What a capture is. "screenshot": one picture. "video": a clip, such as the last 30 seconds of play.
CaptureKind = Literal["screenshot", "video"]


class Capture(BaseModel):
    """A screenshot or a video clip of play, which belongs to a save slot.

    `capture_id` identifies a document.
    Unique index: `capture_id`.
    Lookup indexes: (`user_id`, `game_id`, `created_at`) and (`user_id`, `slot_id`, `created_at`).

    Deleting a save slot leaves its captures, so `slot_id` can name a slot that no longer exists.
    """

    # Written by: create_capture
    # Read by: resolve_capture, update_capture, delete_capture, list_captures
    capture_id: str = Field(description="Identifier of this capture.")

    # Written by: create_capture
    # Read by: list_captures, resolve_capture, update_capture, delete_capture
    user_id: str = Field(description="The user who owns the capture.")

    # Written by: create_capture
    # Read by: list_captures
    game_id: str = Field(
        description="The game of the save slot, copied from the slot so captures can be listed by game."
    )

    # Written by: create_capture
    # Read by: list_captures
    slot_id: str = Field(
        description="The save slot of the session that made the capture."
    )

    # Written by: create_capture
    # Read by: list_captures
    kind: CaptureKind = Field(
        description="Whether the capture is a screenshot or a video clip."
    )

    # Written by: create_capture, update_capture
    # Read by: list_captures
    name: str = Field(
        description="The name the player sees, which starts as the file name the tool gave, such as 'clip-0001.mp4'."
    )

    # Written by: update_capture
    # Read by: list_captures
    caption: str | None = Field(
        default=None,
        description="A text the user wrote about the capture. None when there is none.",
    )

    # Written by: create_capture
    # Read by: resolve_capture, delete_capture
    storage_file_id: str = Field(
        description="The Storage API's identifier of the stored file. No response returns it."
    )

    # Written by: create_capture
    # Read by: list_captures
    size_bytes: int = Field(ge=0, description="Size of the stored file in bytes.")

    # Written by: create_capture
    # Read by: list_captures
    duration_seconds: float | None = Field(
        default=None,
        ge=0,
        description="Length of a video clip in seconds. None for a screenshot.",
    )

    # Written by: create_capture
    # Read by: list_captures
    created_at: datetime = Field(description="When the capture was added.")


class RomFacts(BaseModel):
    """What the Saves API must know about the release a session plays. Embedded in the lease.

    The caller gets these facts from the Games API with the release's files and passes them on, because the Saves API does not call the Games API. They are not stored on the slot, because one game can have releases with different title identifiers. The field names are to be agreed with the Games API (TASK-307).
    """

    # Written by: create_checkout
    # Read by: create_slot_save
    file_name: str | None = Field(
        default=None,
        description="The file name the emulator loads the game under, such as 'Pokemon - Emerald Version (USA, Europe).gba'. Many emulators name the save after it. None for a PC game.",
    )

    # Written by: create_checkout
    # Read by: create_slot_save
    title_id: str | None = Field(
        default=None,
        description="The platform's own identifier of the game, which Sigil read from the file, such as '0004000000055D00'. None where the platform has none.",
    )

    # Written by: create_checkout
    # Read by: create_slot_save
    save_id: str | None = Field(
        default=None,
        description="The name of the game's save folder or file as Sigil gives it, such as '00040000/00055d00'. None where saves are named after the file.",
    )

    # Written by: create_checkout
    # Read by: create_slot_save
    features: int | None = Field(
        default=None,
        description="Sigil's feature flags of the game as one number, such as the flag for a cartridge with a clock. None when Sigil read none.",
    )

    # Written by: create_checkout
    # Read by: create_slot_save
    game_ids: list[str] = Field(
        default_factory=list,
        description="Every identifier the game's saves can carry, as Sigil gives them, such as the disc identifiers of a multi-disc game.",
    )

    # Written by: create_checkout
    # Read by: create_slot_save
    store_app_id: str | None = Field(
        default=None,
        description="For a PC game: the store's identifier of the game, such as a Steam app identifier, which finds its save folders in the Ludusavi Manifest. None for an emulated game.",
    )


class SaveLease(BaseModel):
    """The lease a session holds on a checked-out slot. Each save upload renews it.

    `lease_id` identifies a document.
    Unique index: `lease_id`.
    Lookup index: `slot_id`.

    The lease does not hold the time it expires. That time is in the slot's `checkout`, which is the lock. The lease's record stays after the lock has passed to another lease, because a session can still save under an expired lease, and `latest_version_id` and `base_version_id` then name the parent of that save. The lease also remembers what the slot was checked out for, which is the emulator, its options, the profile and the ROM facts, so a save under the lease is read the same way. A lease's record is removed with its slot.
    """

    # Written by: create_checkout
    # Read by: update_checkout, delete_checkout, create_slot_save
    lease_id: str = Field(
        description="Identifier of this lease, which the Saves API generates and the session sends with each save."
    )

    # Written by: create_checkout
    # Read by: update_checkout, delete_checkout, create_slot_save, delete_slot
    slot_id: str = Field(description="The save slot that was checked out.")

    # Written by: create_checkout
    # Read by: update_checkout, delete_checkout, create_slot_save
    user_id: str = Field(description="The user who owns the slot.")

    # Written by: create_checkout
    # Read by: create_slot_save
    emulator: str = Field(
        description="The emulator the slot was checked out for, as Sigil names it. The archive of the checkout follows its save layout, and so do the archives the session saves."
    )

    # Written by: create_checkout
    # Read by: create_slot_save
    core: str | None = Field(
        default=None,
        description="The libretro core, when the emulator is RetroArch. None otherwise.",
    )

    # Written by: create_checkout
    # Read by: create_slot_save
    options: dict[str, str] = Field(
        default_factory=dict,
        description="Emulator options that change the shape of a save, by option name, as RomM's `option` parameter carries them.",
    )

    # Written by: create_checkout
    # Read by: create_slot_save
    profile: str | None = Field(
        default=None,
        description="The emulator's user profile whose saves are taken, such as a Switch profile identifier. None for an emulator that keeps no profiles.",
    )

    # Written by: create_checkout
    # Read by: create_slot_save
    rom: RomFacts = Field(
        description="The facts of the release the session plays, which name the save's files for this checkout."
    )

    # Written by: create_checkout
    # Read by: create_slot_save
    save_paths: list[str] = Field(
        description="The files and folders the emulator saves to, relative to the save root. The checkout returns them, and a saved archive holds only paths under them."
    )

    # Written by: create_checkout, delete_checkout
    # Read by: delete_checkout
    archive_storage_file_id: str | None = Field(
        default=None,
        description="The Storage API's identifier of the archive built for this checkout, which is deleted when the lease is released. None for an empty slot, and after the release.",
    )

    # Written by: create_checkout
    # Read by: create_slot_save
    base_version_id: str | None = Field(
        default=None,
        description="The slot's current version when the slot was checked out, which is the parent of the lease's first save. None when the slot was empty.",
    )

    # Written by: create_slot_save
    # Read by: create_slot_save
    latest_version_id: str | None = Field(
        default=None,
        description="The version the lease's previous save made, which is the parent of the next save. None until the lease has saved.",
    )

    # Written by: delete_checkout
    # Read by: update_checkout, create_slot_save
    released_at: datetime | None = Field(
        default=None,
        description="When the session released the lease. None while the lease runs, and for a lease that only expired.",
    )


class SlotCheckout(BaseModel):
    """The lock on a save slot, embedded in the slot so that taking it is one atomic write.

    A slot is checked out while `expires_at` is in the future. A lock whose `expires_at` has passed counts as no lock, and the next checkout overwrites it.
    """

    # Written by: create_checkout
    # Read by: create_slot_save, update_checkout, delete_checkout
    lease_id: str = Field(description="The lease that holds the slot.")

    # Written by: create_checkout, update_checkout, create_slot_save
    # Read by: list_slots, get_slot, create_checkout, create_slot_save, update_slot, delete_slot, create_branch, delete_branch
    expires_at: datetime = Field(
        description="When the lock ends unless the lease is renewed. A save under the lease and a renewal both move it forward."
    )


class SaveSlot(BaseModel):
    """One playthrough of a game, pinned to the branch that future sessions continue.

    `slot_id` identifies a document.
    Unique indexes: `slot_id`, and (`user_id`, `game_id`, `name`), which also serves the list of a game's slots.
    """

    # Written by: create_slot
    # Read by: get_slot, update_slot, delete_slot, create_slot_save, create_checkout
    slot_id: str = Field(description="Identifier of this save slot.")

    # Written by: create_slot
    # Read by: list_slots, get_slot, update_slot, delete_slot, create_slot_save, create_checkout, create_branch, delete_branch, list_versions, update_version, export_version
    user_id: str = Field(description="The user who owns the slot.")

    # Written by: create_slot
    # Read by: list_slots, create_slot, create_capture
    game_id: str = Field(
        description="The Games API's identifier of the game, which is one title on one platform. Every save of the slot is of this game."
    )

    # Written by: create_slot
    # Read by: create_slot, create_checkout, create_slot_save, export_version
    platform_slug: str = Field(
        description="The platform of the game as Sigil and RomM name it, such as 'gba' or 'switch'. Sigil needs it to read and convert a save."
    )

    # Written by: create_slot, update_slot
    # Read by: list_slots, get_slot
    name: str = Field(
        min_length=1,
        description="The name the player sees, unique among the user's slots of the game.",
    )

    # Written by: create_slot, create_slot_save
    # Read by: list_slots, get_slot, create_checkout
    required_emulator: str | None = Field(
        default=None,
        description="The only emulator the slot's saves load in. None when the saves can be converted for any emulator of the platform.",
    )

    # Written by: create_slot, create_slot_save, update_slot
    # Read by: list_slots, get_slot, create_slot, create_slot_save, create_checkout, delete_branch
    pinned_branch_id: str | None = Field(
        default=None,
        description="The branch that sessions load and continue. None for an empty slot, which is pinned to the branch its first save starts.",
    )

    # Written by: create_checkout, delete_checkout
    # Read by: list_slots, get_slot, create_checkout, create_slot_save, update_slot, delete_slot, create_branch, delete_branch
    checkout: SlotCheckout | None = Field(
        default=None,
        description="The lock of the lease that holds the slot. None when no lease holds it.",
    )

    # Written by: create_slot
    # Read by: list_slots, get_slot
    created_at: datetime = Field(description="When the slot was created.")


class SaveUnit(BaseModel):
    """The stored form of a save version: one file in storage. Embedded in the version.

    For an emulated game the file is a Sigil unit, which is one raw file, or one ZIP of several files or of the save folders. For a PC game the file is a ZIP of the save folders the Ludusavi Manifest names.
    """

    # Written by: create_slot, create_slot_save, create_branch
    # Read by: create_checkout, export_version
    kind: SaveUnitKind = Field(
        description="Whether Sigil defines the content, or the unit is the ZIP of a PC game's save folders."
    )

    # Written by: create_slot, create_slot_save, create_branch
    # Read by: create_checkout, export_version
    shape: SaveUnitShape = Field(
        description="Whether the unit is one raw file, a flat ZIP of several files, or a ZIP of folders."
    )

    # Written by: create_slot, create_slot_save, create_branch
    # Read by: create_checkout, export_version
    file_name: str = Field(
        description="The name the unit travels under, as Sigil gave it, such as 'save.sram' or '0100ABCD12345000.zip'. Sigil reads the name as a hint when it converts the unit."
    )

    # Written by: create_slot, create_slot_save, create_branch
    # Read by: list_versions
    size_bytes: int = Field(ge=0, description="Size of the stored file in bytes.")

    # Written by: create_slot, create_slot_save, create_branch
    # Read by: create_slot_save
    content_hash: str = Field(
        description="Hash of the unit's content as RomM and Sigil compute it: of the bytes of a raw file, or of the name and hash of each file of a ZIP. Two saves with the same files have the same hash, so a repeated save makes no new version. A change of the in-game clock changes it."
    )

    # Written by: create_slot, create_slot_save, create_branch
    # Read by: create_checkout, export_version, create_slot, create_branch, delete_slot, prune_save_versions
    storage_file_id: str = Field(
        description="The Storage API's identifier of the stored file. No response returns it. Each version has its own stored file, also when it is a copy."
    )


class SaveVersion(BaseModel):
    """One immutable save of a slot, with its parent version and its branch identifier.

    `version_id` identifies a document.
    Unique indexes: `version_id`, and (`branch_id`, `version_number`).
    Lookup index: (`slot_id`, `created_at`).

    The index on (`branch_id`, `version_number`) is what makes a branch a single line. The first child of a version takes its parent's branch and the next number. A second child would take the same pair, so MongoDB refuses it, and the child starts a branch named after itself. A save under an expired lease also starts a branch named after itself when another lease holds the slot, even as a first child.

    Only `is_kept`, `branch_ended_at` and `pruned_at` change after a version is created. The record stays when its stored file is pruned, so the history is complete, and it is removed only with its slot.
    """

    # Written by: create_slot, create_slot_save, create_branch
    # Read by: get_slot, list_slots, list_versions, update_version, export_version, create_branch, create_checkout
    version_id: str = Field(description="Identifier of this save version.")

    # Written by: create_slot, create_slot_save, create_branch
    # Read by: get_slot, list_versions, update_version, export_version, create_branch, delete_branch, delete_slot, prune_save_versions
    slot_id: str = Field(description="The save slot the version belongs to.")

    # Written by: create_slot, create_slot_save, create_branch
    # Read by: get_slot, list_versions, create_branch
    parent_version_id: str | None = Field(
        default=None,
        description="The version this save continued. None for the first save of a slot. A restored copy has the parent of the version it copies.",
    )

    # Written by: create_slot, create_slot_save, create_branch
    # Read by: get_slot, list_slots, list_versions, update_slot, create_slot, create_slot_save, create_checkout, delete_branch, prune_save_versions
    branch_id: str = Field(
        description="The branch the version is on, written once. It is the parent's `branch_id` when the version is the parent's first child, and the version's own `version_id` otherwise."
    )

    # Written by: create_slot, create_slot_save, create_branch
    # Read by: get_slot, list_slots, list_versions, create_slot, create_slot_save, create_checkout, prune_save_versions
    version_number: int = Field(
        ge=1,
        description="Position of the version in its history: 1 without a parent, and otherwise the parent's number plus 1. A restored copy has the number of the version it copies. The latest version of a branch has the highest number.",
    )

    # Written by: delete_branch
    # Read by: get_slot, update_slot
    branch_ended_at: datetime | None = Field(
        default=None,
        description="When the user ended the branch named after this version. Only set on a version whose `version_id` is its `branch_id`. None while the branch is shown.",
    )

    # Written by: create_slot, create_slot_save, create_branch
    # Read by: list_versions
    source: SaveVersionSource = Field(description="What made the version.")

    # Written by: create_slot, create_slot_save, create_branch
    # Read by: list_versions, create_checkout
    emulator: str | None = Field(
        default=None,
        description="The emulator that wrote the save. None for an uploaded save whose emulator is not known.",
    )

    # Written by: create_slot, create_slot_save, create_branch
    # Read by: list_versions
    emulator_version: str | None = Field(
        default=None,
        description="The version of the emulator that wrote the save. None when it is not known.",
    )

    # Written by: create_slot, create_slot_save, create_branch
    # Read by: list_versions
    core: str | None = Field(
        default=None,
        description="The libretro core that wrote the save when the emulator is RetroArch. None otherwise.",
    )

    # Written by: create_slot, create_slot_save, create_branch
    # Read by: create_checkout, export_version, list_versions, create_slot, create_slot_save, create_branch, delete_slot, prune_save_versions
    unit: SaveUnit = Field(
        description="The stored save. A checkout and an export convert it for an emulator, and never change it."
    )

    # Written by: create_slot, create_slot_save, create_branch
    # Read by: get_slot, list_versions, create_slot_save
    total_play_time_seconds: int = Field(
        default=0,
        ge=0,
        description="Play time of the version's whole history: the parent's total plus the time played since the parent.",
    )

    # Written by: update_version
    # Read by: list_versions, prune_save_versions
    is_kept: bool = Field(
        default=False,
        description="True when the user keeps the version, so pruning skips it.",
    )

    # Written by: prune_save_versions
    # Read by: get_slot, list_versions, create_checkout, export_version, create_branch, create_slot
    pruned_at: datetime | None = Field(
        default=None,
        description="When pruning deleted the stored file. `unit` then describes a file that is gone. None while the file exists. The latest version of a branch is never pruned.",
    )

    # Written by: create_slot, create_slot_save, create_branch
    # Read by: get_slot, list_slots, list_versions, prune_save_versions
    created_at: datetime = Field(description="When the save was added.")
