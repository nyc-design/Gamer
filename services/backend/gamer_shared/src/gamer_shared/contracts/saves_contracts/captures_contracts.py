"""Request and response models of the Saves API's Captures Route, one pair per endpoint.

They are shared because another Gamer API calls this route. Only the Saves API's own agent or task edits this module.

A response never holds a database model. `CaptureSummary` is what every endpoint returns for a capture, and it holds no storage identifier and no user. The user a call is for comes from the `X-User-Id` header.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from gamer_shared.pagination import Page

# What a capture is. "screenshot": one picture. "video": a clip, such as the last 30 seconds of play.
CaptureKind = Literal["screenshot", "video"]


class CaptureSummary(BaseModel):
    """One capture as every endpoint returns it."""

    capture_id: str = Field(description="Identifier of the capture.")
    game_id: str = Field(description="The game of the capture's save slot.")
    slot_id: str = Field(
        description="The save slot of the session that made the capture. The slot may have been deleted since."
    )
    kind: CaptureKind = Field(
        description="Whether the capture is a screenshot or a video clip."
    )
    name: str = Field(description="The name the player sees.")
    caption: str | None = Field(
        description="A text the user wrote about the capture. None when there is none."
    )
    size_bytes: int = Field(description="Size of the stored file in bytes.")
    duration_seconds: float | None = Field(
        description="Length of a video clip in seconds. None for a screenshot."
    )
    created_at: datetime = Field(description="When the capture was added.")


# GET /captures


class ListCapturesResponse(BaseModel):
    """What `list_captures` returns."""

    captures: Page[CaptureSummary] = Field(
        description="The captures of the game or of the save slot, newest first."
    )


# POST /captures


class CreateCaptureRequest(BaseModel):
    """What `create_capture` takes as its body: what the caller says about the file of the same multipart request."""

    slot_id: str = Field(
        description="The save slot of the session that made the capture."
    )
    kind: CaptureKind = Field(
        description="Whether the file is a screenshot or a video clip."
    )
    name: str = Field(
        min_length=1,
        description="The file name the tool gave, such as 'clip-0001.mp4', which becomes the name the player sees.",
    )
    duration_seconds: float | None = Field(
        default=None,
        ge=0,
        description="Length of a video clip in seconds. Leave it out for a screenshot.",
    )


class CreateCaptureResponse(BaseModel):
    """What `create_capture` returns."""

    capture: CaptureSummary = Field(description="The new capture.")


# GET /captures/{capture_id}/resolve


class ResolveCaptureResponse(BaseModel):
    """What `resolve_capture` returns."""

    url: str = Field(
        description="A temporary link the capture can be viewed or downloaded from."
    )
    expires_at: datetime | None = Field(
        description="When the link stops working. None when the storage provider gives no time."
    )


# PATCH /captures/{capture_id}


class UpdateCaptureRequest(BaseModel):
    """What `update_capture` takes as its body. A field that is left out is not changed."""

    name: str | None = Field(default=None, min_length=1, description="The new name.")
    caption: str | None = Field(
        default=None,
        description="The new caption. Send null to remove the caption. Leave the field out to keep it.",
    )


class UpdateCaptureResponse(BaseModel):
    """What `update_capture` returns."""

    capture: CaptureSummary = Field(description="The capture after the change.")
