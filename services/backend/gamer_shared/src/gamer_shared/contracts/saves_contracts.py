"""Contracts for the Saves API. Paths are relative to /api.

GET    /saves                                      Page[SaveSlotSummary]
POST   /saves                                      SaveSlotSummary
GET    /saves/{save_slot_id}                       SaveSlotSummary
PATCH  /saves/{save_slot_id}                       SaveSlotSummary
DELETE /saves/{save_slot_id}                       204
GET    /saves/{save_slot_id}/versions              Page[SaveVersionSummary]
GET    /saves/{save_slot_id}/versions/{version_id} SaveVersionSummary
POST   /saves/{save_slot_id}/versions/{version_id}/restore  SaveVersionSummary
PATCH  /saves/{save_slot_id}/versions/{version_id} SaveVersionSummary
DELETE /saves/{save_slot_id}/versions/{version_id} 204
POST   /saves/{save_slot_id}/import                SaveVersionSummary
GET    /saves/{save_slot_id}/export                Download
POST   /saves/{save_slot_id}/checkout              SaveCheckout
POST   /saves/{save_slot_id}/finalize              SaveVersionSummary
DELETE /saves/{save_slot_id}/checkout/{session_id} 204
PUT    /saves/{save_slot_id}/working-files         204
POST   /saves/{save_slot_id}/from-working-files    SaveSlotSummary
GET    /captures                                   Page[CaptureSummary]
POST   /captures                                   CaptureSummary
GET    /captures/{capture_id}                      CaptureSummary
PATCH  /captures/{capture_id}                      CaptureSummary
DELETE /captures/{capture_id}                      204
GET    /captures/{capture_id}/download             Download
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


class Request(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ListRequest(Request):
    limit: int = Field(default=DEFAULT_LIMIT, ge=1, le=MAX_LIMIT)
    offset: int = Field(default=0, ge=0)


class ListSaveSlotsRequest(ListRequest):
    game_id: Name | None = None
    emulator: Name | None = None


class ListSaveVersionsRequest(ListRequest):
    """Select a page of the slot's history."""


class ListCapturesRequest(ListRequest):
    slot_id: Name | None = None
    session_id: Name | None = None


class ExportSaveRequest(Request):
    version_id: Name | None = None


SaveVersionSource = Literal["initial", "session", "upload", "restore", "clock_change"]


class FakeTime(BaseModel):
    """The game resumes at epoch plus accumulated_seconds from this checkpoint."""

    epoch: datetime
    accumulated_seconds: int = Field(default=0, ge=0)


class GameSlot(Request):
    scope: Literal["game"]
    game_id: Name
    required_emulator: Name | None = None


class EmulatorSlot(Request):
    scope: Literal["emulator"]
    required_emulator: Name


class CreateSaveSlotRequest(Request):
    name: Name
    kind: SaveKind
    target: GameSlot | EmulatorSlot = Field(discriminator="scope")
    fake_time_epoch: datetime | None = None

    @model_validator(mode="after")
    def check_emulator(self) -> Self:
        """Require a compatible emulator for a state, including an empty one."""
        if self.kind == "state" and not self.target.required_emulator:
            raise ValueError("State slots require an emulator")
        return self


class UpdateSaveSlotRequest(Request):
    name: Name | None = None
    is_favorite: bool | None = None
    tags: list[Name] | None = None
    # Omitting the epoch preserves the clock. Explicit null disables it.
    fake_time_epoch: datetime | None = None


class UpdateSaveVersionRequest(Request):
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
    deleted_at: datetime | None = None


class SaveSlotSummary(BaseModel):
    slot_id: str
    name: str
    kind: SaveKind
    game_id: str | None = None
    required_emulator: str | None = None
    current_version: SaveVersionSummary
    checked_out: bool
    is_favorite: bool
    tags: list[str]
    total_play_time_seconds: int = Field(ge=0)
    last_played_at: datetime | None = None


class ImportSaveRequest(Request):
    storage_file_id: Name
    emulator: Name | None = None


class Download(BaseModel):
    url: AnyHttpUrl
    expires_at: datetime


class CheckOutSaveSlotRequest(Request):
    session_id: Name
    arcade_id: Name
    sigil_emulator: Name | None = None


class SaveCheckout(BaseModel):
    base_version_id: str
    base_hash: str | None
    fake_time: FakeTime | None = None
    native_paths: list[str]
    storage_file_id: str | None
    expires_at: datetime


class CheckoutWrite(Request):
    session_id: Name
    # Even an empty slot has an initial version, but no content hash.
    base_version_id: Name
    base_hash: Name | None


class FinalizeSaveSlotRequest(CheckoutWrite):
    """Identify the checkout and base version after the session flushes its files."""


class RecordWorkingFileRequest(CheckoutWrite):
    path: Name
    # A deletion has no stored file.
    storage_file_id: Name | None
    size_bytes: int = Field(ge=0)
    written_at: datetime


class CreateFromWorkingFilesRequest(CheckoutWrite):
    name: Name
    kind: SaveKind
    paths: list[Name] = Field(min_length=1)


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
