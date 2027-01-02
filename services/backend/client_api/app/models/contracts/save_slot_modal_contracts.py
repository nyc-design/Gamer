"""Request and response models of the Client API's Save Slot Modal Route, one pair per endpoint.

Every class is a stub without fields. The Client API's contracts task fills them in from the capability lines of each endpoint.
They stay in this service because no other Gamer API calls this route.
"""

from pydantic import BaseModel

# GET /save-slots/{slot_id}


class GetSaveSlotResponse(BaseModel):
    """What `get_save_slot` returns."""


# PUT /save-slots/{slot_id}/name


class SetSaveSlotNameRequest(BaseModel):
    """What `set_save_slot_name` takes as its body."""


class SetSaveSlotNameResponse(BaseModel):
    """What `set_save_slot_name` returns."""


# PUT /save-slots/{slot_id}/branch


class SetSaveSlotBranchRequest(BaseModel):
    """What `set_save_slot_branch` takes as its body."""


class SetSaveSlotBranchResponse(BaseModel):
    """What `set_save_slot_branch` returns."""


# POST /save-slots/{slot_id}/saves


class CreateSaveSlotSaveRequest(BaseModel):
    """What `create_save_slot_save` takes as its body."""


class CreateSaveSlotSaveResponse(BaseModel):
    """What `create_save_slot_save` returns."""


# PUT /save-slots/versions/{version_id}/keep


class SetSaveSlotVersionKeepRequest(BaseModel):
    """What `set_save_slot_version_keep` takes as its body."""


class SetSaveSlotVersionKeepResponse(BaseModel):
    """What `set_save_slot_version_keep` returns."""


# POST /save-slots/versions/{version_id}/restore


class RestoreSaveSlotVersionRequest(BaseModel):
    """What `restore_save_slot_version` takes as its body."""


class RestoreSaveSlotVersionResponse(BaseModel):
    """What `restore_save_slot_version` returns."""


# GET /save-slots/versions/{version_id}/export


class ExportSaveSlotVersionResponse(BaseModel):
    """What `export_save_slot_version` returns."""


# POST /save-slots/branches/{branch_id}/copy


class CopySaveSlotBranchRequest(BaseModel):
    """What `copy_save_slot_branch` takes as its body."""


class CopySaveSlotBranchResponse(BaseModel):
    """What `copy_save_slot_branch` returns."""
