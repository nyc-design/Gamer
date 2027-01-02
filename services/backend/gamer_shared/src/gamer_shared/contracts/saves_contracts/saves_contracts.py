"""Request and response models of the Saves API's Saves Route, one pair per endpoint.

Every class is a stub without fields. The Saves API's contracts task fills them in from the capability lines of each endpoint.
They are shared because another Gamer API calls this route. Only the Saves API's own agent or task edits this module.
"""

from pydantic import BaseModel

# GET /slots


class ListSlotsResponse(BaseModel):
    """What `list_slots` returns."""


# POST /slots


class CreateSlotRequest(BaseModel):
    """What `create_slot` takes as its body."""


class CreateSlotResponse(BaseModel):
    """What `create_slot` returns."""


# GET /slots/{slot_id}


class GetSlotResponse(BaseModel):
    """What `get_slot` returns."""


# PATCH /slots/{slot_id}


class UpdateSlotRequest(BaseModel):
    """What `update_slot` takes as its body."""


class UpdateSlotResponse(BaseModel):
    """What `update_slot` returns."""


# POST /slots/{slot_id}/saves


class CreateSlotSaveRequest(BaseModel):
    """What `create_slot_save` takes as its body."""


class CreateSlotSaveResponse(BaseModel):
    """What `create_slot_save` returns."""


# POST /checkouts


class CreateCheckoutRequest(BaseModel):
    """What `create_checkout` takes as its body."""


class CreateCheckoutResponse(BaseModel):
    """What `create_checkout` returns."""


# PATCH /checkouts/{lease_id}


class UpdateCheckoutRequest(BaseModel):
    """What `update_checkout` takes as its body."""


class UpdateCheckoutResponse(BaseModel):
    """What `update_checkout` returns."""


# POST /branches


class CreateBranchRequest(BaseModel):
    """What `create_branch` takes as its body."""


class CreateBranchResponse(BaseModel):
    """What `create_branch` returns."""


# GET /versions


class ListVersionsResponse(BaseModel):
    """What `list_versions` returns."""


# GET /versions/files/{file_id}/resolve


class ResolveVersionFileResponse(BaseModel):
    """What `resolve_version_file` returns."""


# PATCH /versions/{version_id}


class UpdateVersionRequest(BaseModel):
    """What `update_version` takes as its body."""


class UpdateVersionResponse(BaseModel):
    """What `update_version` returns."""


# GET /versions/{version_id}/export


class ExportVersionResponse(BaseModel):
    """What `export_version` returns."""
