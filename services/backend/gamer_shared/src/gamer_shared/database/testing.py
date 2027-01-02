# gamer_shared/database/testing.py

"""Real MongoDB databases for any service's test suite.

    # tests/conftest.py
    pytest_plugins = ["gamer_shared.database.testing"]

``mongodb`` gives a test an empty database that is dropped afterwards.
``sample_database`` gives a service the records of its ``tests/samples.py``,
which stay after the test so they can be browsed.

``MONGODB_TEST_URI`` names the server. Without it the fixtures use localhost,
and start the MongoDB of the repository's ``compose.yaml`` when none answers.
"""

import os
import subprocess
from collections.abc import AsyncIterator, Iterator
from typing import Any
from uuid import uuid4

import pytest
from pymongo import AsyncMongoClient, MongoClient
from pymongo.database import Database
from pymongo.errors import PyMongoError

from gamer_shared.database.mongo import MongoCollection, MongoDatabase
from gamer_shared.runtime import ServiceRuntime

LOCAL_URI = "mongodb://localhost:27017"


@pytest.fixture(scope="session")
def mongodb_uri() -> str:
    """The URI of a MongoDB server that answers."""

    uri = os.environ.get("MONGODB_TEST_URI")

    if uri is not None:
        return uri

    with MongoClient(LOCAL_URI, serverSelectionTimeoutMS=1000) as client:
        try:
            client.admin.command("ping")

        except PyMongoError:
            # Docker Compose looks for `compose.yaml` in this folder and then in each folder above it.
            command = ["docker", "compose", "up", "--detach", "--wait", "mongodb"]

            try:
                subprocess.run(command, check=True, capture_output=True, text=True)

            except (OSError, subprocess.CalledProcessError) as error:
                reason = getattr(error, "stderr", None) or error
                pytest.skip(f"No MongoDB on localhost, and it did not start: {reason}")

    return LOCAL_URI


@pytest.fixture
async def mongodb(mongodb_uri: str) -> AsyncIterator[tuple[str, str]]:
    """``(uri, database name)`` of a database that is dropped again after the test."""

    client = AsyncMongoClient(mongodb_uri, serverSelectionTimeoutMS=10_000)
    name = f"test-{uuid4().hex}"

    yield mongodb_uri, name

    await client.drop_database(name)
    await client.close()


@pytest.fixture
def sample_database(
    mongodb_uri: str, monkeypatch: pytest.MonkeyPatch
) -> Iterator[Database[dict[str, Any]]]:
    """The service's database, holding only the records of its ``tests/samples.py``.

    The name is fixed, such as ``example_games_api`` for the Games API. The
    database is emptied before the test and not after it, so the records can be
    browsed during and after a run.
    """

    # Only a service has these two modules, so this shared module cannot import them at the top.
    from app.core.runtime import runtime
    from tests.samples import SAMPLES

    name = f"example_{runtime.settings.service_name.replace('-', '_')}"
    monkeypatch.setattr(runtime.settings, "mongodb_uri", mongodb_uri)
    monkeypatch.setattr(runtime.settings, "mongodb_database", name)
    forget_database(runtime)

    with MongoClient(
        mongodb_uri, tz_aware=True, uuidRepresentation="standard"
    ) as client:
        client.drop_database(name)

        for collection, documents in SAMPLES.items():
            client[name][collection].insert_many(
                [document.model_dump() for document in documents]
            )

        yield client[name]

    forget_database(runtime)


def forget_database(runtime: ServiceRuntime) -> None:
    """Make ``runtime`` connect again, with its current settings, the next time its database is used."""

    for name, value in list(vars(runtime).items()):
        if isinstance(value, MongoDatabase | MongoCollection):
            delattr(runtime, name)
