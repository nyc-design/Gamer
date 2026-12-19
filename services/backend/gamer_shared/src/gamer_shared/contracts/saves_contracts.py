"""Contracts for the Saves API. Paths are relative to /api.

A save travels as a Sigil binary: the body of the request or of the response, with the media type `SIGIL_MEDIA_TYPE`. A route that takes one takes its other values as query parameters. A route that answers with one names the version in the `SAVE_VERSION_ID_HEADER` response header.

POST   /saves/slots                                       SaveSlotSummary (optional Sigil binary)
GET    /saves/slots                                       Page[SaveSlotSummary]
GET    /saves/slots/{save_slot_id}                        SaveSlotSummary
PATCH  /saves/slots/{save_slot_id}                        SaveSlotSummary
DELETE /saves/slots/{save_slot_id}                        204
POST   /saves/slots/{save_slot_id}/checkout               Sigil binary, or 204 for a slot with no file yet
POST   /saves/slots/{save_slot_id}/versions               SaveVersionSummary (takes a Sigil binary)
DELETE /saves/slots/{save_slot_id}/checkout/{session_id}  204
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
# "session": added by the session that held the slot's checkout.
# "clock_change": the user changed the in-game clock. No route creates this one yet.
SaveVersionSource = Literal["initial", "upload", "copy", "session", "clock_change"]

SIGIL_MEDIA_TYPE = "application/octet-stream"
# The response header that names the version whose Sigil binary is the response body.
SAVE_VERSION_ID_HEADER = "X-Save-Version-Id"
# The response header of a checkout that says when its lease ends, as an ISO 8601 time.
SAVE_CHECKOUT_EXPIRES_AT_HEADER = "X-Save-Checkout-Expires-At"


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

    # Makes another live version of this slot the current version. The version that was current stays in the history, where pruning treats it as any other version.
    current_version_id: Name | None = None
    name: Name | None = None
    is_favorite: bool | None = None
    tags: list[Name] | None = None


# --- checkouts ---


class CheckOutSaveSlotRequest(Request):
    session_id: Name
    arcade_id: Name


class AddSaveVersionRequest(Request):
    """The query parameters of `add_save_version`. The Sigil binary is the request body."""

    # The session that holds the slot's checkout.
    session_id: Name
    # True makes the new version the slot's current version. False only adds it to the history.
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


class SaveSlotSummary(BaseModel):
    slot_id: str
    game_id: str
    name: str
    kind: SaveKind
    required_emulator: str | None = None
    current_version: SaveVersionSummary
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
