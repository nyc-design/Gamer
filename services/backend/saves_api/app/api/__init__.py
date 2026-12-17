"""Parameters shared by the Saves and Captures routes."""

from typing import Annotated

from fastapi import Header, Query

UserId = Annotated[str, Header(alias="X-User-Id", min_length=1)]
Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0)]
