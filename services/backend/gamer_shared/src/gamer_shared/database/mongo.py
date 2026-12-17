# gamer_shared/database/mongo.py

"""One way for every service to talk to its MongoDB database.

A service names its collections once, each with the Pydantic model its
documents are, and from then on reads and writes models rather than dicts::

    # storage_api/app/core/runtime.py
    class StorageRuntime(ServiceRuntime):
        @cached_property
        def files(self) -> MongoCollection[StorageFile]:
            return self.database.collection("files", StorageFile)

    # a route
    file = await runtime.files.find_one({"user_id": user_id, "file_id": file_id})
    found = await runtime.files.page({"user_id": user_id}, page, sort=[("created_at", 1)])
    written = await runtime.files.replace_many(files, key="file_id", upsert=True)

Filters, updates and sorts are plain MongoDB ones; nothing here invents a query
language. A document is the model's ``model_dump()``, and Mongo's own ``_id`` is
left out of what is read back, so a model needs no field for it and carries its
own id (``file_id``, ...) under a unique index.

The client is PyMongo's native async one and connects on first use.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from functools import cached_property
from typing import Any, Generic, TypeVar

from pydantic import BaseModel
from pymongo import AsyncMongoClient, ReplaceOne
from pymongo.asynchronous.collection import AsyncCollection
from pymongo.errors import BulkWriteError

from gamer_shared.core.errors import ConfigurationError
from gamer_shared.core.logging import get_logger
from gamer_shared.core.settings import SharedSettings
from gamer_shared.pagination import Page, PageParams

logger = get_logger(__name__)

Model = TypeVar("Model", bound=BaseModel)

Filter = Mapping[str, Any]
Sort = Sequence[tuple[str, int]]

NO_ID = {"_id": False}


class MongoCollection(Generic[Model]):
    """One collection whose documents are all ``model``."""

    def __init__(
        self, collection: AsyncCollection[dict[str, Any]], model: type[Model]
    ) -> None:
        self.collection = collection
        self.model = model

    async def find_one(self, filter: Filter) -> Model | None:
        document = await self.collection.find_one(filter, NO_ID)

        return self.model.model_validate(document) if document is not None else None

    async def find(
        self, filter: Filter, *, sort: Sort | None = None, skip: int = 0, limit: int = 0
    ) -> list[Model]:
        """Every match, or ``limit`` of them after ``skip``."""

        cursor = self.collection.find(filter, NO_ID, sort=sort, skip=skip, limit=limit)

        return [self.model.model_validate(document) async for document in cursor]

    async def page(
        self, filter: Filter, page: PageParams, *, sort: Sort | None = None
    ) -> Page[Model]:
        """One page of the matches for a list endpoint. Give a ``sort`` so pages do not overlap."""

        return page.page(
            await self.find(filter, sort=sort, skip=page.offset, limit=page.limit),
            total=await self.count(filter),
        )

    async def count(self, filter: Filter) -> int:
        return await self.collection.count_documents(filter)

    async def insert(self, *documents: Model) -> None:
        if documents:
            await self.collection.insert_many(
                [document.model_dump() for document in documents]
            )

    async def replace(
        self, filter: Filter, document: Model, *, upsert: bool = False
    ) -> bool:
        """Save the whole model over the one document matching ``filter``; False when there was none."""

        result = await self.collection.replace_one(
            filter, document.model_dump(), upsert=upsert
        )

        return result.matched_count > 0

    async def replace_many(
        self, documents: Sequence[Model], *, key: str, upsert: bool = False
    ) -> list[Model]:
        """Save each model over the document with the same ``key``, in one batch. Returns the ones that were written.

        The batch is unordered, so one document MongoDB rejects (a unique
        index, a document too large) does not stop the others; it is logged
        and left out of what comes back. A caller answering per document
        builds its answer from the return value, not from what it sent.
        """

        if not documents:
            return []

        try:
            await self.collection.bulk_write(
                [
                    ReplaceOne(
                        {key: getattr(document, key)},
                        document.model_dump(),
                        upsert=upsert,
                    )
                    for document in documents
                ],
                ordered=False,
            )

        except BulkWriteError as failed:
            rejected = {
                error["index"]: error["errmsg"]
                for error in failed.details["writeErrors"]
            }
            logger.warning(
                "Documents were not written",
                collection=self.collection.name,
                errors=list(rejected.values()),
            )

            return [
                document
                for index, document in enumerate(documents)
                if index not in rejected
            ]

        return list(documents)

    async def update(self, filter: Filter, update: Mapping[str, Any]) -> int:
        """Apply a MongoDB update (``{"$set": ...}``) to every match; how many changed."""

        result = await self.collection.update_many(filter, update)

        return result.modified_count

    async def delete(self, filter: Filter) -> int:
        """Delete every match; how many there were."""

        result = await self.collection.delete_many(filter)

        return result.deleted_count

    async def create_index(self, keys: str | Sort, *, unique: bool = False) -> None:
        """Idempotent, so a service declares its indexes at startup."""

        await self.collection.create_index(keys, unique=unique)


class MongoDatabase:
    """The one database a service owns, from ``MONGODB_URI`` and ``MONGODB_DATABASE``."""

    def __init__(self, settings: SharedSettings) -> None:
        self.settings = settings

    @cached_property
    def client(self) -> AsyncMongoClient[dict[str, Any]]:
        if not self.settings.mongodb_uri:
            raise ConfigurationError("MONGODB_URI is not configured")

        # Datetimes come back timezone-aware, as the models write them.
        return AsyncMongoClient(
            self.settings.mongodb_uri, tz_aware=True, uuidRepresentation="standard"
        )

    def collection(self, name: str, model: type[Model]) -> MongoCollection[Model]:
        # No name falls back to the database in the URI's path.
        return MongoCollection(
            self.client.get_database(self.settings.mongodb_database)[name], model
        )

    async def aclose(self) -> None:
        if "client" in self.__dict__:
            await self.client.close()
