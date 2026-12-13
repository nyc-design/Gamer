# gamer_shared/database/testing.py

"""A real, empty MongoDB database per test, for any service's test suite.

    # tests/conftest.py
    from gamer_shared.database.testing import mongodb  # noqa: F401

``MONGODB_TEST_URI`` names the server (CI sets it); without it the fixture
tries localhost and skips the test when nothing answers there::

    docker run --rm -d --network host mongo:8
"""

import os
from collections.abc import AsyncIterator
from uuid import uuid4

import pytest
from pymongo import AsyncMongoClient
from pymongo.errors import PyMongoError


@pytest.fixture
async def mongodb() -> AsyncIterator[tuple[str, str]]:
    """``(uri, database name)`` of a database that is dropped again after the test."""

    uri = os.environ.get("MONGODB_TEST_URI")
    client = AsyncMongoClient(
        uri or "mongodb://localhost:27017",
        serverSelectionTimeoutMS=1000 if uri is None else 10_000,
    )
    name = f"test-{uuid4().hex}"

    try:
        await client.admin.command("ping")

    except PyMongoError:
        await client.close()

        # A server that was asked for and is not there is a failure, not a skip.
        if uri is not None:
            raise

        pytest.skip("No MongoDB on localhost; set MONGODB_TEST_URI")

    yield uri or "mongodb://localhost:27017", name

    await client.drop_database(name)
    await client.close()
