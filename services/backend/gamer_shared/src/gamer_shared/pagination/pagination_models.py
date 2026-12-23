# gamer_shared/pagination/pagination_models.py

"""One pagination shape for every list endpoint.

A route takes ``?limit=&offset=`` and answers with a :class:`Page`::

    @router.get("/torrents")
    async def list_torrents(page: PageQuery) -> Page[Torrent]:
        rows = await torrents.find(query).skip(page.offset).limit(page.limit).to_list()

        return page.page(rows, total=await torrents.count_documents(query))

Offset rather than cursor: lists here are one user's library, small enough to
skip through, and offsets work under any sort a route offers. Filters and sort
stay the route's own query params.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Annotated, Generic, TypeVar

from fastapi import Depends, Query
from pydantic import BaseModel, Field

T = TypeVar("T")

DEFAULT_LIMIT = 50
MAX_LIMIT = 200


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int = Field(description="Every match, not just this page.")
    limit: int
    offset: int


# A dataclass resolved with Depends rather than a Pydantic query model: FastAPI
# only spreads a query model into params when it is the route's sole query
# argument, and list routes carry filters beside it. For the same reason this
# module does not postpone annotations; FastAPI reads them off the class.
@dataclass(frozen=True, slots=True)
class PageParams:
    limit: Annotated[int, Query(ge=1, le=MAX_LIMIT)] = DEFAULT_LIMIT
    offset: Annotated[int, Query(ge=0)] = 0

    def page(self, items: Sequence[T], *, total: int) -> Page[T]:
        return Page(
            items=list(items), total=total, limit=self.limit, offset=self.offset
        )


PageQuery = Annotated[PageParams, Depends()]
