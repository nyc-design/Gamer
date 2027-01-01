"""Request and response models of the Arcade API's Firmware Route, one pair per endpoint.

Every class is a stub without fields. The Arcade API's contracts task fills them in from the capability lines of each endpoint.
They are shared because another Gamer API calls this route. Only the Arcade API's own agent or task edits this module.
"""

from pydantic import BaseModel

# GET /firmware


class ListFirmwareResponse(BaseModel):
    """What `list_firmware` returns."""


# POST /firmware


class CreateFirmwareRequest(BaseModel):
    """What `create_firmware` takes as its body."""


class CreateFirmwareResponse(BaseModel):
    """What `create_firmware` returns."""
