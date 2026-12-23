"""MongoCollection against a real MongoDB: models in, models out."""

from __future__ import annotations

from collections.abc import AsyncIterator
from datetime import UTC, datetime

import pytest
from gamer_shared.core.errors import ConfigurationError
from gamer_shared.core.settings import SharedSettings
from gamer_shared.database import MongoCollection, MongoDatabase
from gamer_shared.pagination import PageParams
from gamer_shared.runtime import ServiceRuntime
from pydantic import BaseModel
from pymongo.errors import OperationFailure


class Part(BaseModel):
    name: str


class Film(BaseModel):
    film_id: str
    user_id: str
    year: int = 2000
    parts: list[Part] = []
    added_at: datetime = datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)


@pytest.fixture
async def films(
    settings: SharedSettings, mongodb: tuple[str, str]
) -> AsyncIterator[MongoCollection[Film]]:
    database = MongoDatabase(
        settings.model_copy(
            update={"mongodb_uri": mongodb[0], "mongodb_database": mongodb[1]}
        )
    )

    yield database.collection("films", Film)

    await database.aclose()


async def test_a_model_comes_back_as_it_went_in(films: MongoCollection[Film]) -> None:
    film = Film(film_id="f1", user_id="u1", parts=[Part(name="a")])

    await films.insert(film)

    # Nested models, timezone-aware datetimes; Mongo's own _id is not in the way.
    assert await films.find_one({"film_id": "f1"}) == film
    assert await films.find_one({"film_id": "nope"}) is None


async def test_find_sorts_skips_and_limits(films: MongoCollection[Film]) -> None:
    await films.insert(
        *(
            Film(film_id=f"f{year}", user_id="u1", year=year)
            for year in (2003, 2001, 2002)
        )
    )
    await films.insert(Film(film_id="other", user_id="u2"))
    await films.insert()

    found = await films.find({"user_id": "u1"}, sort=[("year", 1)], skip=1, limit=1)

    assert [film.year for film in found] == [2002]
    assert len(await films.find({})) == 4
    assert await films.count({"user_id": "u1"}) == 3


async def test_page_carries_the_total_of_every_match(
    films: MongoCollection[Film],
) -> None:
    await films.insert(
        *(
            Film(film_id=f"f{year}", user_id="u1", year=year)
            for year in range(2000, 2005)
        )
    )

    page = await films.page(
        {"user_id": "u1"}, PageParams(limit=2, offset=4), sort=[("year", 1)]
    )

    assert (
        [film.year for film in page.items],
        page.total,
        page.limit,
        page.offset,
    ) == ([2004], 5, 2, 4)


async def test_replace_update_and_delete(films: MongoCollection[Film]) -> None:
    film = Film(film_id="f1", user_id="u1")

    assert await films.replace({"film_id": "f1"}, film) is False
    assert await films.replace({"film_id": "f1"}, film, upsert=True) is False

    film.year = 1999

    assert await films.replace({"film_id": "f1"}, film) is True
    assert await films.find({}) == [film]

    assert await films.update({"user_id": "u1"}, {"$set": {"year": 1998}}) == 1
    assert await films.delete({"year": 1998}) == 1
    assert await films.count({}) == 0


async def test_replace_many_writes_one_batch_and_returns_what_was_written(
    films: MongoCollection[Film],
) -> None:
    await films.create_index([("user_id", 1), ("year", 1)], unique=True)
    await films.insert(
        Film(film_id="f1", user_id="u1", year=2001),
        Film(film_id="taken", user_id="u1", year=2005),
    )

    updated = Film(film_id="f1", user_id="u1", year=2002)
    clashing = Film(film_id="f2", user_id="u1", year=2005)
    new = Film(film_id="f3", user_id="u1", year=2003)

    # The one MongoDB rejects does not stop the ones after it.
    assert await films.replace_many(
        [updated, clashing, new], key="film_id", upsert=True
    ) == [updated, new]
    assert await films.find({}, sort=[("year", 1)]) == [
        updated,
        new,
        Film(film_id="taken", user_id="u1", year=2005),
    ]

    # Without upsert, a document that is not there yet is simply not created.
    assert await films.replace_many(
        [Film(film_id="f9", user_id="u9")], key="film_id"
    ) == [Film(film_id="f9", user_id="u9")]
    assert await films.count({"film_id": "f9"}) == 0
    assert await films.replace_many([], key="film_id") == []


async def test_a_unique_index_can_be_declared_again_and_is_enforced(
    films: MongoCollection[Film],
) -> None:
    await films.create_index("film_id", unique=True)
    await films.create_index("film_id", unique=True)
    await films.create_index([("user_id", 1), ("year", -1)])

    await films.insert(Film(film_id="f1", user_id="u1"))

    with pytest.raises(OperationFailure, match="duplicate key"):
        await films.insert(Film(film_id="f1", user_id="u2"))


async def test_the_database_name_may_come_from_the_uri(
    settings: SharedSettings, mongodb: tuple[str, str]
) -> None:
    uri, name = mongodb
    database = MongoDatabase(
        settings.model_copy(update={"mongodb_uri": f"{uri.rstrip('/')}/{name}"})
    )

    await database.collection("films", Film).insert(Film(film_id="f1", user_id="u1"))

    assert database.collection("films", Film).collection.database.name == name

    await database.aclose()


async def test_an_unconfigured_database_fails_on_first_use_not_on_import(
    settings: SharedSettings,
) -> None:
    runtime = ServiceRuntime(settings)

    with pytest.raises(ConfigurationError, match="MONGODB_URI"):
        runtime.database.collection("films", Film)

    # Nothing connected, so closing has nothing to wait for.
    await runtime.aclose()
