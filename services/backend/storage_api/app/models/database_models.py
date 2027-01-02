"""Database models of the Storage API, one class per MongoDB document.

`StorageFile` is the one object label of the capability note and the one collection of the LikeC4 model. The location classes and `FileTransfer` are embedded in a `StorageFile` and have no collection. The Torrents Route stores nothing, because it asks the debrid service each time.

A caller keeps only `file_id`. The identifier stays the same when the file is moved, so a save version or a game file never has to be rewritten after a move.

Above each field, "Written by" and "Read by" name the route functions that create or change the field and those that use it. `run_file_transfer` is the background job that copies the content of a file from one location to another; it has no code yet.
"""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field

# What can be done with a file right now.
# "awaiting_content": the record exists and the caller has not uploaded the content yet.
# "caching": a debrid service is still downloading the torrent the file is part of.
# "copying": the file was created as a copy and `run_file_transfer` has not finished it.
# "ready": the content is at `location` and a download link can be resolved.
# "failed": the content never arrived, and `failure_reason` says why.
StorageFileStatus = Literal["awaiting_content", "caching", "copying", "ready", "failed"]


class CloudLocation(BaseModel):
    """A file in the cloud storage of a user, such as Google Drive, OneDrive, Dropbox or an S3-compatible bucket."""

    # Written by: create_file, update_file
    # Read by: set_file_content, get_file, resolve_file, delete_file, run_file_transfer
    kind: Literal["cloud"] = "cloud"

    # Written by: create_file, update_file
    # Read by: set_file_content, get_file, resolve_file, delete_file, run_file_transfer
    connection_id: str = Field(
        description="The Credentials API connection of the cloud storage provider, which gives the provider's name and the user's token."
    )

    # Written by: create_file, update_file
    # Read by: set_file_content, resolve_file, delete_file, run_file_transfer
    path: str = Field(
        description="Path of the file below Gamer's folder on the provider, such as 'saves/slot-1/version-3/card.srm'. The caller chooses it."
    )

    # Written by: set_file_content, run_file_transfer
    # Read by: get_file, resolve_file, delete_file, run_file_transfer
    provider_file_id: str | None = Field(
        default=None,
        description="The provider's own identifier of the file, for a provider that addresses files by identifier, such as Google Drive. None until the content is stored, and for a provider that addresses files by path.",
    )

    # Written by: create_file
    # Read by: set_file_content
    upload_session: str | None = Field(
        default=None,
        description="The provider's handle of a started upload, such as a resumable upload link, to which the content is sent in parts. None when no upload is open.",
    )


class DebridLocation(BaseModel):
    """One file inside a torrent that a debrid service holds, such as Real-Debrid or TorBox."""

    # Written by: create_file
    # Read by: get_file, resolve_file, update_file, delete_file, run_file_transfer
    kind: Literal["debrid"] = "debrid"

    # Written by: create_file
    # Read by: get_file, resolve_file, delete_file, run_file_transfer
    connection_id: str = Field(
        description="The Credentials API connection of the debrid service, which gives the service's name and the user's key."
    )

    # Written by: create_file
    # Read by: create_file, delete_file
    info_hash: str = Field(
        description="The info hash of the torrent, in lower-case hexadecimal. Files of one torrent share it, and the torrent is removed from the service when the last of them is deleted."
    )

    # Written by: create_file
    # Read by: create_file
    torrent_link: str = Field(
        description="The magnet link, or the link of the .torrent file, that the torrent was added with."
    )

    # Written by: create_file
    # Read by: get_file, resolve_file, delete_file, run_file_transfer
    provider_torrent_id: str = Field(
        description="The debrid service's own identifier of the torrent in the user's account."
    )

    # Written by: create_file
    # Read by: get_file, resolve_file, run_file_transfer
    path_in_torrent: str = Field(
        description="Path of this file inside the torrent, such as 'Pack/Game (USA).iso'."
    )


class LinkLocation(BaseModel):
    """A file on any HTTP server that a source or the user links to directly. There is no account, only the link."""

    # Written by: create_file
    # Read by: resolve_file, run_file_transfer
    kind: Literal["link"] = "link"

    # Written by: create_file
    # Read by: resolve_file, run_file_transfer
    url: str = Field(description="The link as it was given, before any redirect.")


class InternalLocation(BaseModel):
    """A file in Gamer's own object storage, which belongs to no user's account, such as the logo of a platform."""

    # Written by: create_file, update_file
    # Read by: set_file_content, get_file, resolve_file, delete_file, run_file_transfer
    kind: Literal["internal"] = "internal"

    # Written by: create_file, update_file
    # Read by: set_file_content, get_file, resolve_file, delete_file, run_file_transfer
    object_key: str = Field(
        description="Key of the object in Gamer's bucket, such as 'assets/platforms/snes/logo.png'. The caller chooses it."
    )


# Where the content of a file is. `kind` says which of the four classes a stored document holds.
FileLocation = Annotated[
    CloudLocation | DebridLocation | LinkLocation | InternalLocation,
    Field(discriminator="kind"),
]


class FileTransfer(BaseModel):
    """A copy of a file's content from one location to another, which `run_file_transfer` carries out.

    A file that `create_file` made as a copy has `status` "copying" and reads from `source`, and `destination` equals the file's `location`.
    A file that `update_file` moves stays "ready" at its old `location`, which equals `source`. When the copy is complete, the file's `location` becomes `destination` and the old content is deleted.
    """

    # Written by: create_file, update_file
    # Read by: run_file_transfer
    source: FileLocation = Field(description="Where the content is read from.")

    # Written by: create_file, update_file
    # Read by: run_file_transfer, get_file
    destination: FileLocation = Field(description="Where the content is written to.")

    # Written by: create_file, update_file
    # Read by: run_file_transfer
    delete_source_when_complete: bool = Field(
        description="True for a move, whose old content is deleted once the copy is complete. False for a copy, whose source belongs to another file or to nobody."
    )

    # Written by: run_file_transfer
    # Read by: get_file
    progress: float = Field(
        default=0.0,
        ge=0,
        le=1,
        description="The part of the content that has been copied, from 0 to 1.",
    )

    # Written by: run_file_transfer
    # Read by: get_file
    failure_reason: str | None = Field(
        default=None,
        description="Why a move failed, in words the user can read. None while the move runs. A failed move leaves the file ready at its old location. A failed copy sets the file's own `failure_reason` instead.",
    )

    # Written by: create_file, update_file
    # Read by: get_file
    started_at: datetime = Field(description="When the copy or move was requested.")


class StorageFile(BaseModel):
    """One stored file: where it is, on which provider, and the state of an upload or a copy.

    `file_id` identifies a document.
    Unique index: `file_id`.
    Lookup index: (`user_id`, `location.info_hash`), which finds the other files of a torrent.

    The Storage API does not know what a file is for. The Saves API, the Games API and the Arcade API each keep `file_id` in their own documents.
    """

    # Written by: create_file
    # Read by: set_file_content, get_file, resolve_file, update_file, delete_file, run_file_transfer
    file_id: str = Field(
        description="Identifier of this file, which the Storage API generates. A move does not change it."
    )

    # Written by: create_file
    # Read by: create_file, set_file_content, get_file, resolve_file, update_file, delete_file
    user_id: str | None = Field(
        description="The user who owns the file. None for a file in Gamer's own storage that every user shares, such as the logo of a platform."
    )

    # Written by: create_file
    # Read by: get_file, resolve_file
    name: str = Field(
        description="The file name with its extension, such as 'Game (USA).iso', which a download is saved under."
    )

    # Written by: create_file, set_file_content, get_file
    # Read by: get_file, resolve_file, run_file_transfer
    size_bytes: int | None = Field(
        default=None,
        ge=0,
        description="Size of the content in bytes. None until it is known, which is after the upload for uploaded content and after the first answer of the link or the debrid service otherwise.",
    )

    # Written by: create_file, set_file_content
    # Read by: get_file, resolve_file
    content_type: str | None = Field(
        default=None,
        description="The media type of the content, such as 'image/png', which a download link answers with. None when the caller gave none.",
    )

    # Written by: create_file, set_file_content, get_file, run_file_transfer
    # Read by: set_file_content, get_file, resolve_file, update_file, delete_file
    status: StorageFileStatus = Field(
        description="What can be done with the file right now. `get_file` changes it from 'caching' to 'ready' or 'failed' when the debrid service reports that."
    )

    # Written by: get_file
    # Read by: get_file
    caching_progress: float | None = Field(
        default=None,
        ge=0,
        le=1,
        description="The part of the torrent the debrid service has downloaded, from 0 to 1, as of the last `get_file`. None unless `status` is 'caching'.",
    )

    # Written by: create_file, set_file_content, get_file, run_file_transfer
    # Read by: get_file
    failure_reason: str | None = Field(
        default=None,
        description="Why the content never arrived, in words the user can read, such as 'The link answers 404'. None unless `status` is 'failed'.",
    )

    # Written by: create_file, run_file_transfer
    # Read by: set_file_content, get_file, resolve_file, update_file, delete_file
    location: FileLocation = Field(
        description="Where the content is, or where it will be for a file that is not ready yet. A finished move replaces it."
    )

    # Written by: create_file, update_file, run_file_transfer
    # Read by: get_file, update_file, delete_file, run_file_transfer
    transfer: FileTransfer | None = Field(
        default=None,
        description="The copy or move that is running or that failed last. None when there is none. `run_file_transfer` removes it when the copy or move is complete.",
    )

    # Written by: create_file
    # Read by: get_file
    created_at: datetime = Field(description="When the record was created.")

    # Written by: create_file, set_file_content, get_file, update_file, run_file_transfer
    # Read by: get_file
    updated_at: datetime = Field(
        description="When `status`, `location` or `transfer` last changed."
    )
