"""Sample records of the Storage API, which its tests and the database `example_storage_api` use.

Write one realistic record per database model as a constant, such as `POKEMON_X = Game(...)`, and list it in `SAMPLES`. A record that names something of another service uses the identifier from that service's `tests/samples.py`.
"""

from pydantic import BaseModel

# Each collection name with the records the collection starts with.
SAMPLES: dict[str, list[BaseModel]] = {}
