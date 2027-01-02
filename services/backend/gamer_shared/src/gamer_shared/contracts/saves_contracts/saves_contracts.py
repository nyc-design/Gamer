"""Request and response models of the Saves API's Saves Route, one pair per endpoint.

They are shared because another Gamer API calls this route. Only the Saves API's own agent or task edits this module.

A response never holds a database model. `SaveSlotSummary` and `SaveVersionSummary` are what every endpoint returns for a slot and a version, and neither holds a storage identifier or the user.

The user a call is for comes from the `X-User-Id` header, so no model here has a `user_id`. Rules 15, 16 and 21 to 28 of `docs/api-conventions.md` define what the fields mean.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from gamer_shared.pagination import Page

# What a save slot holds.
# "save": the game's own save, such as a battery file or a memory card.
# "state": an emulator's snapshot of the whole machine, such as an mGBA `.ss1` file, which only that emulator reads.
SaveSlotKind = Literal["save", "state"]

# How the console clock of a save slot moves between sessions.
# "real": the emulator uses the real clock, and no clock is set.
# "paused": the clock stops between sessions. A session starts at the clock of the version it loads plus the slot's gap.
# "running": the clock keeps running between sessions. A session starts at the clock of the version it loads plus the real time since that version was saved.
ClockMode = Literal["real", "paused", "running"]


# Models that several endpoints share


class RomFacts(BaseModel):
    """What the Saves API must know about the release a save belongs to, to place and convert the save.

    The caller gets these facts from the Games API with the release's files and passes them on unchanged, because the Saves API does not call the Games API. The field names are to be agreed with the Games API (TASK-307).
    """

    file_name: str | None = Field(
        default=None,
        description="The file name the emulator loads the game under, such as 'Pokemon - Emerald Version (USA, Europe).gba'. Many emulators name the save after it. None for a PC game.",
    )
    title_id: str | None = Field(
        default=None,
        description="The platform's own identifier of the game, which Sigil read from the file, such as '0004000000055D00'. None where the platform has none.",
    )
    save_id: str | None = Field(
        default=None,
        description="The name of the game's save folder or file as Sigil gives it, such as '00040000/00055d00'. None where saves are named after the file.",
    )
    features: int | None = Field(
        default=None,
        description="Sigil's feature flags of the game as one number. None when Sigil read none.",
    )
    game_ids: list[str] = Field(
        default_factory=list,
        description="Every identifier the game's saves can carry, as Sigil gives them, such as the disc identifiers of a multi-disc game.",
    )
    steam_app_id: str | None = Field(
        default=None,
        description="For a PC game: the Steam app identifier, which finds the game's save folders in the Ludusavi Manifest. None for an emulated game, and for a PC game that is not on Steam.",
    )


class EmulatorTarget(BaseModel):
    """The emulator a save is in the layout of, or is to be converted for, with the release it plays.

    The fields are named as RomM's save endpoints name them. The runner of a PC game, such as Proton, is an emulator here.
    """

    emulator: str = Field(
        description="The emulator, as Sigil names it, such as 'mgba' or 'azahar'."
    )
    core: str | None = Field(
        default=None,
        description="The libretro core, when the emulator is RetroArch. None otherwise.",
    )
    options: dict[str, str] = Field(
        default_factory=dict,
        description="Emulator options that change the shape of a save, by option name, as RomM's `option` parameter carries them.",
    )
    profile: str | None = Field(
        default=None,
        description="The emulator's user profile whose saves are meant, such as a Switch profile identifier. None for an emulator that keeps no profiles.",
    )
    rom: RomFacts = Field(
        default_factory=RomFacts,
        description="The facts of the release, which name the save's files for this emulator.",
    )


class SaveUpload(BaseModel):
    """What a caller says about a save it sends.

    The save itself is the file of the same multipart request: one raw file or one archive with paths relative to the save root. Sigil reads the file's name as a hint, so the caller sends the name the emulator gave it.
    """

    client: str = Field(
        description="The client the save comes from, such as 'gamer-arcade', 'gamer-web' or the name of a RomM client."
    )
    target: EmulatorTarget | None = Field(
        default=None,
        description="The emulator whose layout the save is in, with the ROM facts. None when the user uploads a save file whose emulator is not known, which Sigil then recognises by its content.",
    )
    emulator_version: str | None = Field(
        default=None,
        description="The version of the emulator that wrote the save. None when it is not known.",
    )
    console_clock_at: datetime | None = Field(
        default=None,
        description="The date and time the emulated console showed when the save was made, written as if it were UTC. None when the game ran on the real clock.",
    )
    played_seconds: int = Field(
        default=0,
        ge=0,
        description="The seconds played since the previous save of the same session, or since the session started for its first save. 0 for an upload that is not from a session.",
    )


class SaveVersionSummary(BaseModel):
    """One save version as every endpoint returns it."""

    version_id: str = Field(description="Identifier of the save version.")
    slot_id: str = Field(description="The save slot the version belongs to.")
    parent_version_id: str | None = Field(
        description="The version this save continued. None for the first save of a slot."
    )
    branch_id: str = Field(description="The branch the version is on.")
    version_number: int = Field(
        description="Position of the version in its history, starting at 1."
    )
    copied_from_version_id: str | None = Field(
        description="The version this one is a copy of, for a restore or a slot created from another slot's save. None otherwise."
    )
    client: str = Field(description="The client the save came from.")
    emulator: str | None = Field(
        description="The emulator that wrote the save. None when it is not known."
    )
    emulator_version: str | None = Field(
        description="The version of that emulator. None when it is not known."
    )
    core: str | None = Field(
        description="The libretro core that wrote the save. None when the emulator is not RetroArch."
    )
    size_bytes: int = Field(description="Size of the stored save in bytes.")
    console_clock_at: datetime | None = Field(
        description="The date and time the emulated console showed when the save was made, written as if it were UTC. None when the game ran on the real clock."
    )
    total_play_time_seconds: int = Field(
        description="Play time of the version's whole history."
    )
    is_kept: bool = Field(
        description="True when the user keeps the version, so pruning skips it."
    )
    is_pruned: bool = Field(
        description="True when pruning deleted the stored save, so the version can no longer be loaded, restored or downloaded."
    )
    created_at: datetime = Field(description="When the save was added.")


class SaveSlotSummary(BaseModel):
    """One save slot as every endpoint returns it, with its current version."""

    slot_id: str = Field(description="Identifier of the save slot.")
    game_id: str = Field(description="The Games API's identifier of the game.")
    platform_slug: str = Field(description="The platform of the game, such as 'gba'.")
    kind: SaveSlotKind = Field(
        description="Whether the slot holds saves or save states."
    )
    name: str = Field(description="The name the player sees.")
    required_emulator: str | None = Field(
        description="The only emulator the slot's saves load in. None when any emulator of the platform can load them."
    )
    pinned_branch_id: str | None = Field(
        description="The branch that sessions load and continue. None for an empty slot."
    )
    current_version: SaveVersionSummary | None = Field(
        description="The latest version of the pinned branch, which a session loads. It carries the slot's play time and console clock. None for an empty slot."
    )
    clock_mode: ClockMode = Field(
        description="How the console clock moves between sessions."
    )
    clock_gap_seconds: int = Field(
        description="With the clock mode 'paused': the seconds added to the loaded version's clock when a session starts."
    )
    next_console_clock_at: datetime | None = Field(
        description="The console clock the user set for the next session, written as if it were UTC. None when the user set none."
    )
    checked_out_until: datetime | None = Field(
        description="When the lease that holds the slot expires. None when the slot is not checked out."
    )
    created_at: datetime = Field(description="When the slot was created.")


class SaveBranch(BaseModel):
    """One branch of a save slot. A branch is not stored: it is the versions that carry its identifier plus the versions they grew out of."""

    branch_id: str = Field(
        description="Identifier of the branch, which is the identifier of its first version."
    )
    latest_version: SaveVersionSummary = Field(
        description="The version with the highest number on the branch."
    )
    split_after_version_id: str | None = Field(
        description="The version the branch split off after, which is the parent of its first version. None for the branch a slot's first save started."
    )
    is_pinned: bool = Field(description="True when the slot is pinned to this branch.")
    is_ended: bool = Field(
        description="True when the user ended the branch, which hides it."
    )


# GET /slots


class ListSlotsResponse(BaseModel):
    """What `list_slots` returns."""

    slots: list[SaveSlotSummary] = Field(
        description="The user's save slots of the game, oldest first."
    )


# POST /slots


class CreateSlotRequest(BaseModel):
    """What `create_slot` takes as its body.

    The slot starts empty unless `upload` or `copy_from_branch_id` is given. At most one of the two is allowed. The request is multipart, and the file is sent exactly when `upload` is given.
    """

    game_id: str = Field(description="The Games API's identifier of the game.")
    platform_slug: str = Field(
        description="The platform of the game as Sigil and RomM name it, such as 'gba'."
    )
    name: str = Field(
        min_length=1,
        description="The name the player sees, unique among the user's slots of the game.",
    )
    kind: SaveSlotKind = Field(
        default="save",
        description="Whether the slot holds saves or save states. It cannot be changed later.",
    )
    required_emulator: str | None = Field(
        default=None,
        description="For a state slot: the one emulator whose states it holds, which is required and cannot be changed later. Leave it out for a save slot.",
    )
    clock_mode: ClockMode = Field(
        default="real", description="How the console clock moves between sessions."
    )
    clock_gap_seconds: int = Field(
        default=300,
        ge=0,
        description="With the clock mode 'paused': the seconds added to the loaded version's clock when a session starts.",
    )
    next_console_clock_at: datetime | None = Field(
        default=None,
        description="The console clock the first session starts at, written as if it were UTC. None to start from the clock the mode gives.",
    )
    upload: SaveUpload | None = Field(
        default=None,
        description="Describes the save sent with the request, which becomes the slot's first version. None when no save is sent.",
    )
    copy_from_branch_id: str | None = Field(
        default=None,
        description="A branch of another slot of the same game. A copy of its latest version becomes the slot's first version. None to copy nothing.",
    )


class CreateSlotResponse(BaseModel):
    """What `create_slot` returns."""

    slot: SaveSlotSummary = Field(description="The new slot.")


# GET /slots/{slot_id}


class GetSlotResponse(BaseModel):
    """What `get_slot` returns."""

    slot: SaveSlotSummary = Field(description="The slot with its clock settings.")
    branches: list[SaveBranch] = Field(
        description="Every branch of the slot, the pinned branch first, then by the date of the latest version, newest first. Ended branches are included."
    )


# PATCH /slots/{slot_id}


class UpdateSlotRequest(BaseModel):
    """What `update_slot` takes as its body. A field that is left out is not changed."""

    name: str | None = Field(default=None, min_length=1, description="The new name.")
    pinned_branch_id: str | None = Field(
        default=None,
        description="The branch to pin the slot to, which is refused while the slot is checked out.",
    )
    clock_mode: ClockMode | None = Field(
        default=None, description="How the console clock moves between sessions."
    )
    clock_gap_seconds: int | None = Field(
        default=None,
        ge=0,
        description="With the clock mode 'paused': the seconds added to the loaded version's clock when a session starts.",
    )
    next_console_clock_at: datetime | None = Field(
        default=None,
        description="The console clock the next session starts at, written as if it were UTC. Send null to remove a clock that was set. Leave the field out to keep it.",
    )


class UpdateSlotResponse(BaseModel):
    """What `update_slot` returns."""

    slot: SaveSlotSummary = Field(description="The slot after the change.")


# POST /slots/{slot_id}/saves


class CreateSlotSaveRequest(SaveUpload):
    """What `create_slot_save` takes as its body: what the caller says about the save in the file of the same multipart request."""

    lease_id: str | None = Field(
        default=None,
        description="The lease the session holds on the slot. None for an upload with no lease, which is refused while the slot is checked out.",
    )


class CreateSlotSaveResponse(BaseModel):
    """What `create_slot_save` returns."""

    version: SaveVersionSummary = Field(
        description="The version the save made. When the files are identical to the previous save, this is that previous version."
    )
    is_new_version: bool = Field(
        description="False when the files were identical to the previous save, so no version was made."
    )
    is_on_pinned_branch: bool = Field(
        description="False when the save started a side branch, so the slot's current version did not change. The user can pin the slot to `version.branch_id` to continue from this save."
    )
    lease_expires_at: datetime | None = Field(
        description="When the lease now expires, because a save renews it. None for an upload with no lease, and for a save under a lease that no longer holds the slot."
    )


# POST /checkouts


class CreateCheckoutRequest(BaseModel):
    """What `create_checkout` takes as its body."""

    slot_id: str = Field(description="The save slot to check out.")
    target: EmulatorTarget = Field(
        description="The emulator the session runs, with the ROM facts of the release it plays."
    )
    can_set_clock: bool = Field(
        description="Whether the client can start the emulator at a given date and time. A slot whose clock mode is 'paused' or 'running' is refused when this is false."
    )


class CreateCheckoutResponse(BaseModel):
    """What `create_checkout` returns."""

    lease_id: str = Field(
        description="Identifier of the lease, which the session sends with each save, renewal and release."
    )
    expires_at: datetime = Field(
        description="When the lease expires unless a save or a renewal moves it forward."
    )
    version: SaveVersionSummary | None = Field(
        description="The version that was checked out, which the caller downloads with `export_version`. None for an empty slot."
    )
    save_paths: list[str] = Field(
        description="The files and folders the emulator saves to, relative to its save root, or to its state folder for a state slot. The caller sends back what is under them. Given for an empty slot too."
    )
    console_clock_at: datetime | None = Field(
        description="The date and time to start the emulator at, written as if it were UTC. None when the slot uses the real clock."
    )


# PATCH /checkouts/{lease_id}


class UpdateCheckoutResponse(BaseModel):
    """What `update_checkout` returns."""

    lease_id: str = Field(description="Identifier of the lease that was renewed.")
    expires_at: datetime = Field(description="When the lease now expires.")


# POST /branches


class CreateBranchRequest(BaseModel):
    """What `create_branch` takes as its body."""

    version_id: str = Field(
        description="The older version to restore. Its slot must not be checked out."
    )


class CreateBranchResponse(BaseModel):
    """What `create_branch` returns."""

    version: SaveVersionSummary = Field(
        description="The copy that was made, which is the first version of the new branch. Its `branch_id` names the branch, and the slot is not pinned to it yet."
    )


# GET /versions


class ListVersionsResponse(BaseModel):
    """What `list_versions` returns."""

    versions: Page[SaveVersionSummary] = Field(
        description="The versions of the slot, or of one branch with the versions it grew out of, newest first."
    )


# PATCH /versions/{version_id}


class UpdateVersionRequest(BaseModel):
    """What `update_version` takes as its body. A field that is left out is not changed."""

    is_kept: bool | None = Field(
        default=None,
        description="True to keep the version, so pruning skips it. False to stop keeping it.",
    )


class UpdateVersionResponse(BaseModel):
    """What `update_version` returns."""

    version: SaveVersionSummary = Field(description="The version after the change.")


# GET /versions/{version_id}/export


class ExportVersionQuery(BaseModel):
    """The query parameters of `export_version`. The endpoint answers with the file's bytes, so it has no response model.

    They are the fields of `EmulatorTarget` written flat, because a query string holds no nested values. Without `emulator`, the version is sent as it is stored.
    """

    emulator: str | None = Field(
        default=None,
        description="The emulator to convert the save for, as Sigil names it. Leave it out to get the save as it is stored.",
    )
    core: str | None = Field(
        default=None,
        description="The libretro core, when the emulator is RetroArch.",
    )
    option: list[str] | None = Field(
        default=None,
        description="Emulator options that change the shape of a save, each written as 'name=value' and given once per option, as RomM's `option` parameter.",
    )
    profile: str | None = Field(
        default=None,
        description="The emulator's user profile to place the save under, such as a Switch profile identifier.",
    )
    rom_file_name: str | None = Field(
        default=None, description="`RomFacts.file_name` of the release."
    )
    rom_title_id: str | None = Field(
        default=None, description="`RomFacts.title_id` of the release."
    )
    rom_save_id: str | None = Field(
        default=None, description="`RomFacts.save_id` of the release."
    )
    rom_features: int | None = Field(
        default=None, description="`RomFacts.features` of the release."
    )
    rom_game_id: list[str] | None = Field(
        default=None,
        description="`RomFacts.game_ids` of the release, given once per identifier.",
    )
    rom_steam_app_id: str | None = Field(
        default=None, description="`RomFacts.steam_app_id` of the release."
    )
