"""Parameters shared by the Saves and Captures routes."""

from typing import Annotated

from fastapi import Depends
from gamer_shared.dependencies.auth.permissions import Permission

from app.core.runtime import runtime

ReadUserId = Annotated[
    str, Depends(runtime.auth.require_user_id(Permission.SAVES_READ))
]
WriteUserId = Annotated[
    str, Depends(runtime.auth.require_user_id(Permission.SAVES_WRITE))
]
