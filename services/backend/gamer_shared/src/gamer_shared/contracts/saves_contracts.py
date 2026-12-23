"""Contracts for the Saves API. Paths are relative to /api.

A save travels as a Sigil binary: the body of the request or of the response, with the media type `SIGIL_MEDIA_TYPE`. A route that takes one takes its other values as query parameters. A route that answers with one names the version in the `SAVE_VERSION_ID_HEADER` response header.

A client changes a slot under a lease. `check_out_save_slot` answers with the current version and names a new lease in the `SAVE_LEASE_ID_HEADER` response header. No other client can check the slot out or change it until the lease is released or ends, six hours later by default. The client sends each new save to `add_save_version` with the lease's ID. The new version becomes current when the slot's current version is still the one the lease started from, even after the lease has ended. Otherwise another client changed the slot in the meantime, so the new version becomes a branch, listed in the slot's `branch_version_ids`, and the user decides with `update_save_slot` whether the branch becomes current or ends.

POST   /saves/slots                                       SaveSlotSummary (optional Sigil binary)
GET    /saves/slots                                       Page[SaveSlotSummary]
GET    /saves/slots/{save_slot_id}                        SaveSlotSummary
PATCH  /saves/slots/{save_slot_id}                        SaveSlotSummary
DELETE /saves/slots/{save_slot_id}                        204
POST   /saves/slots/{save_slot_id}/checkout               Sigil binary, or 204 for a slot with no file yet
POST   /saves/slots/{save_slot_id}/versions               AddedSaveVersion (takes a Sigil binary)
DELETE /saves/slots/{save_slot_id}/checkout/{lease_id}    204
GET    /saves/versions                                    Page[SaveVersionSummary]
GET    /saves/versions/{version_id}                       SaveVersionSummary
PUT    /saves/versions/{version_id}/pin                   SaveVersionSummary
GET    /saves/export                                      Sigil binary
GET    /captures                                          Page[CaptureSummary]
POST   /captures                                          CaptureSummary
GET    /captures/{capture_id}                             CaptureSummary
PATCH  /captures/{capture_id}                             CaptureSummary
DELETE /captures/{capture_id}                             204
GET    /captures/{capture_id}/download                    Download
"""

from datetime import datetime
from typing import Annotated, Literal, Self

from pydantic import (
    AnyHttpUrl,
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StringConstraints,
    model_validator,
)

from gamer_shared.pagination import DEFAULT_LIMIT, MAX_LIMIT

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
SaveKind = Literal["save", "state"]
CaptureKind = Literal["screenshot", "video"]

# "initial": the empty first version of a slot that was created without a save.
# "upload": the Sigil binary sent when the slot was created.
# "copy": the first version of a slot that was created from a version of another slot.
# "session": added under a lease by the client that checked the slot out.
# "clock_change": the user changed the in-game clock. No route creates this one yet.
SaveVersionSource = Literal["initial", "upload", "copy", "session", "clock_change"]

SIGIL_MEDIA_TYPE = "application/octet-stream"
# The response header that names the version whose Sigil binary is the response body.
SAVE_VERSION_ID_HEADER = "X-Save-Version-Id"
# The response header of a checkout that names the lease the Saves API created for it.
SAVE_LEASE_ID_HEADER = "X-Save-Lease-Id"
# The response header of a checkout that says when its lease ends, as an ISO 8601 time.
SAVE_LEASE_EXPIRES_AT_HEADER = "X-Save-Lease-Expires-At"


class Request(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ListRequest(Request):
    limit: int = Field(default=DEFAULT_LIMIT, ge=1, le=MAX_LIMIT)
    offset: int = Field(default=0, ge=0)


class FakeTime(BaseModel):
    """The game resumes at epoch plus accumulated_seconds from this checkpoint."""

    epoch: datetime
    accumulated_seconds: int = Field(default=0, ge=0)


# --- save slots ---


class CreateSaveSlotRequest(Request):
    """The query parameters of `create_save_slot`. The new slot starts from `source_version_id`, from the Sigil binary in the request body, or empty when the request has neither. A request with both is refused."""

    game_id: Name
    name: Name
    kind: SaveKind
    # The only emulator the slot works in. Required for a state slot, because a state loads only in the emulator that wrote it.
    required_emulator: Name | None = None
    # A version of any slot of the same user and game, whose save the new slot starts from.
    source_version_id: Name | None = None
    # Starts the in-game clock of a game that reads the real-time clock, such as Pokémon.
    fake_time_epoch: datetime | None = None

    @model_validator(mode="after")
    def check_emulator(self) -> Self:
        """Require a compatible emulator for a state, including an empty one."""
        if self.kind == "state" and not self.required_emulator:
            raise ValueError("State slots require an emulator")
        return self


class ListSaveSlotsRequest(ListRequest):
    game_id: Name


class UpdateSaveSlotRequest(Request):
    """Only the fields that are sent change."""

    # Makes another live version of this slot the current version, for example a branch from `branch_version_ids`, which then leaves that list. When the new current version does not descend from the version that was current, the version that was current joins `branch_version_ids`, because its line is now a branch.
    current_version_id: Name | None = None
    # Ends the branches whose newest versions are named, which must be in `branch_version_ids`. The versions leave that list and stay in the history, where pruning treats them as any other version.
    ended_branch_version_ids: list[Name] | None = None
    name: Name | None = None
    is_favorite: bool | None = None
    tags: list[Name] | None = None

    @model_validator(mode="after")
    def check_branches(self) -> Self:
        """Refuse to end the branch that the same request makes current."""
        if self.current_version_id in (self.ended_branch_version_ids or []):
            raise ValueError("A branch cannot be made current and ended at once")
        return self


# --- leases ---


class CheckOutSaveSlotRequest(Request):
    # The play session that checks the slot out, recorded on the versions it adds. None for a client that is not a session.
    session_id: Name | None = None


class AddSaveVersionRequest(Request):
    """The query parameters of `add_save_version`. The Sigil binary is the request body."""

    # The lease that `check_out_save_slot` named. The lease may have ended.
    lease_id: Name
    # True makes the new version current when the slot's current version is still the one the lease started from. False always adds the new version as a branch.
    promote: bool = True
    # What wrote the save.
    emulator: Name | None = None
    emulator_version: Name | None = None
    core: Name | None = None
    session_play_time_seconds: int = Field(default=0, ge=0)
    # The in-game clock when the save was written, for a slot that has a clock. The epoch stays the parent version's.
    fake_time_accumulated_seconds: int | None = Field(default=None, ge=0)


# --- save versions ---


class VersionSelection(Request):
    """Names versions by exactly one of its fields."""

    @model_validator(mode="after")
    def check_one_selector(self) -> Self:
        """Refuse a request that names no selector, or more than one."""
        selectors = self.selectors()
        if sum(value is not None for value in selectors.values()) != 1:
            raise ValueError(f"Send exactly one of {', '.join(selectors)}")
        return self

    def selectors(self) -> dict[str, str | None]:
        raise NotImplementedError


class ListSaveVersionsRequest(ListRequest, VersionSelection):
    """Lists the versions of one slot, or of every slot of one game."""

    save_slot_id: Name | None = None
    game_id: Name | None = None

    def selectors(self) -> dict[str, str | None]:
        return {"save_slot_id": self.save_slot_id, "game_id": self.game_id}


class ExportSaveVersionRequest(VersionSelection):
    """Downloads one version, or the current version of one slot."""

    version_id: Name | None = None
    save_slot_id: Name | None = None

    def selectors(self) -> dict[str, str | None]:
        return {"version_id": self.version_id, "save_slot_id": self.save_slot_id}


class ToggleSaveVersionPinRequest(Request):
    is_pinned: StrictBool


class SaveVersionSummary(BaseModel):
    version_id: str
    slot_id: str
    parent_version_id: str | None
    source: SaveVersionSource
    created_at: datetime
    content_digest: str | None
    size_bytes: int
    emulator: str | None = None
    emulator_version: str | None = None
    core: str | None = None
    fake_time: FakeTime | None = None
    session_play_time_seconds: int = Field(ge=0)
    is_pinned: bool
    # Set when pruning deleted the version's file. The record stays, so the history stays complete.
    deleted_at: datetime | None = None


class AddedSaveVersion(BaseModel):
    """The answer of `add_save_version`."""

    version: SaveVersionSummary
    # True when the new version is now the slot's current version. False when it became a branch, because another client changed the slot after the lease ended, or because the request said `promote=false`.
    became_current: bool


class SaveSlotSummary(BaseModel):
    slot_id: str
    game_id: str
    name: str
    kind: SaveKind
    required_emulator: str | None = None
    current_version: SaveVersionSummary
    # The newest version of each branch. A branch is a lineage: following `parent_version_id` back from the listed version gives the branch's history. So a version added on top of a listed version replaces it in the list. A version that was current and is an ancestor of the new current version is not listed, because the lineage of the new current version includes it. When the user makes a version current that does not descend from the version that was current, the version that was current is listed, because its line is now a branch. A listed version leaves the list when the user makes it current or ends its branch.
    branch_version_ids: list[str]
    # True while a lease holds the slot, so the slot cannot be checked out or changed.
    checked_out: bool
    is_favorite: bool
    tags: list[str]
    total_play_time_seconds: int = Field(ge=0)
    last_played_at: datetime | None = None


# --- captures ---


class ListCapturesRequest(ListRequest):
    slot_id: Name | None = None
    session_id: Name | None = None


class Download(BaseModel):
    url: AnyHttpUrl
    expires_at: datetime


class CreateCaptureRequest(Request):
    slot_id: Name
    session_id: Name
    kind: CaptureKind
    file_name: Name
    storage_file_id: Name
    size_bytes: int = Field(ge=0)
    duration_seconds: float | None = Field(default=None, ge=0)


class UpdateCaptureRequest(Request):
    file_name: Name


class CaptureSummary(BaseModel):
    capture_id: str
    slot_id: str
    session_id: str
    kind: CaptureKind
    file_name: str
    size_bytes: int
    duration_seconds: float | None = None
    created_at: datetime
