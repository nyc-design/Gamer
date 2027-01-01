"""Request and response models of the Storage API's Files Route, one pair per endpoint.

Every class is a stub without fields. The Storage API's contracts task fills them in from the capability lines of each endpoint.
They are shared because another Gamer API calls this route. Only the Storage API's own agent or task edits this module.
"""

from pydantic import BaseModel

# POST /files


class CreateFileRequest(BaseModel):
    """What `create_file` takes as its body."""


class CreateFileResponse(BaseModel):
    """What `create_file` returns."""


# PUT /files/{file_id}/content


class SetFileContentResponse(BaseModel):
    """What `set_file_content` returns."""


# GET /files/{file_id}


class GetFileResponse(BaseModel):
    """What `get_file` returns."""


# GET /files/{file_id}/resolve


class ResolveFileResponse(BaseModel):
    """What `resolve_file` returns."""


# PATCH /files/{file_id}


class UpdateFileRequest(BaseModel):
    """What `update_file` takes as its body."""


class UpdateFileResponse(BaseModel):
    """What `update_file` returns."""
