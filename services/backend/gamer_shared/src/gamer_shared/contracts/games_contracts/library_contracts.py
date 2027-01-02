"""Request and response models of the Games API's Library Route, one pair per endpoint.

Every class is a stub without fields. The Games API's contracts task fills them in from the capability lines of each endpoint.
They are shared because another Gamer API calls this route. Only the Games API's own agent or task edits this module.
"""

from pydantic import BaseModel

# POST /library


class CreateLibraryItemRequest(BaseModel):
    """What `create_library_item` takes as its body."""


class CreateLibraryItemResponse(BaseModel):
    """What `create_library_item` returns."""


# GET /library


class ListLibraryItemsResponse(BaseModel):
    """What `list_library_items` returns."""


# GET /library/files


class ListLibraryFilesResponse(BaseModel):
    """What `list_library_files` returns."""


# GET /library/{item_id}


class GetLibraryItemResponse(BaseModel):
    """What `get_library_item` returns."""


# PATCH /library/{item_id}


class UpdateLibraryItemRequest(BaseModel):
    """What `update_library_item` takes as its body."""


class UpdateLibraryItemResponse(BaseModel):
    """What `update_library_item` returns."""


# POST /library/releases


class CreateLibraryReleaseRequest(BaseModel):
    """What `create_library_release` takes as its body."""


class CreateLibraryReleaseResponse(BaseModel):
    """What `create_library_release` returns."""


# PATCH /library/releases/{release_id}


class UpdateLibraryReleaseRequest(BaseModel):
    """What `update_library_release` takes as its body."""


class UpdateLibraryReleaseResponse(BaseModel):
    """What `update_library_release` returns."""


# POST /library/dlc


class CreateLibraryDlcRequest(BaseModel):
    """What `create_library_dlc` takes as its body."""


class CreateLibraryDlcResponse(BaseModel):
    """What `create_library_dlc` returns."""


# PATCH /library/dlc/{dlc_id}


class UpdateLibraryDlcRequest(BaseModel):
    """What `update_library_dlc` takes as its body."""


class UpdateLibraryDlcResponse(BaseModel):
    """What `update_library_dlc` returns."""


# GET /library/files/{file_id}/resolve


class ResolveLibraryFileResponse(BaseModel):
    """What `resolve_library_file` returns."""
