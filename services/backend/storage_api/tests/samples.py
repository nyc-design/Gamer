"""Sample records of the Storage API, which its tests and the database `example_storage_api` use.

Write one realistic record per database model as a constant, such as `POKEMON_X = Game(...)`, and list it in `SAMPLES`. A record that names something of another service uses the identifier from that service's `tests/samples.py`.

`StorageFile` is the only database model. It has one record per kind of location and per status, because an endpoint behaves differently for each.
"""

from datetime import UTC, datetime

from pydantic import BaseModel

from app.models.database_models import (
    CloudLocation,
    DebridLocation,
    FileTransfer,
    InternalLocation,
    LinkLocation,
    StorageFile,
)

# The user who owns every sample file, and that user's two connections in the Credentials API.
# The Credentials API has no sample records yet. Its `tests/samples.py` is to use these three identifiers.
USER_ID = "user-ash"
GOOGLE_DRIVE_CONNECTION_ID = "connection-ash-google-drive"
REAL_DEBRID_CONNECTION_ID = "connection-ash-real-debrid"

# The torrent that holds Pokemon X, which the debrid service has cached.
POKEMON_X_INFO_HASH = "3b1a5c0e9d7f4a2b8c6d1e0f9a8b7c6d5e4f3a2b"

# A file of a cached torrent on the debrid service, which can be played at once.
POKEMON_X_ROM = StorageFile(
    file_id="file-pokemon-x-rom",
    user_id=USER_ID,
    name="Pokemon X (USA).3ds",
    size_bytes=1_778_384_896,
    status="ready",
    location=DebridLocation(
        connection_id=REAL_DEBRID_CONNECTION_ID,
        info_hash=POKEMON_X_INFO_HASH,
        torrent_link=f"magnet:?xt=urn:btih:{POKEMON_X_INFO_HASH}&dn=Pokemon+X+and+Y",
        provider_torrent_id="RD7KQ2XJ4MZTA",
        path_in_torrent="Pokemon X and Y/Pokemon X (USA).3ds",
    ),
    created_at=datetime(2027, 1, 2, 9, 0, tzinfo=UTC),
    updated_at=datetime(2027, 1, 2, 9, 0, tzinfo=UTC),
)

# A file of a torrent that the debrid service is still downloading.
WIND_WAKER_ROM = StorageFile(
    file_id="file-wind-waker-rom",
    user_id=USER_ID,
    name="The Legend of Zelda - The Wind Waker (USA).rvz",
    status="caching",
    caching_progress=0.4,
    location=DebridLocation(
        connection_id=REAL_DEBRID_CONNECTION_ID,
        info_hash="9f8e7d6c5b4a39281706f5e4d3c2b1a098765432",
        torrent_link="magnet:?xt=urn:btih:9f8e7d6c5b4a39281706f5e4d3c2b1a098765432",
        provider_torrent_id="RD2HV9PLC6WNE",
        path_in_torrent="The Legend of Zelda - The Wind Waker (USA).rvz",
    ),
    created_at=datetime(2027, 1, 2, 9, 30, tzinfo=UTC),
    updated_at=datetime(2027, 1, 2, 9, 42, tzinfo=UTC),
)

# A file that is played straight from an HTTP link.
ANGUNA_ROM = StorageFile(
    file_id="file-anguna-rom",
    user_id=USER_ID,
    name="Anguna.gba",
    size_bytes=2_097_152,
    content_type="application/octet-stream",
    status="ready",
    location=LinkLocation(url="https://files.example.org/homebrew/gba/Anguna.gba"),
    created_at=datetime(2027, 1, 2, 10, 0, tzinfo=UTC),
    updated_at=datetime(2027, 1, 2, 10, 0, tzinfo=UTC),
)

# A link that stopped answering before the file could be used.
BROKEN_LINK_ROM = StorageFile(
    file_id="file-broken-link-rom",
    user_id=USER_ID,
    name="Tobu Tobu Girl.gb",
    status="failed",
    failure_reason="The link answers 404.",
    location=LinkLocation(
        url="https://files.example.org/homebrew/gb/Tobu%20Tobu%20Girl.gb"
    ),
    created_at=datetime(2027, 1, 2, 10, 5, tzinfo=UTC),
    updated_at=datetime(2027, 1, 2, 10, 5, tzinfo=UTC),
)

# A save file that was uploaded to the user's cloud storage.
POKEMON_X_SAVE = StorageFile(
    file_id="file-pokemon-x-save",
    user_id=USER_ID,
    name="main",
    size_bytes=415_232,
    content_type="application/octet-stream",
    status="ready",
    location=CloudLocation(
        connection_id=GOOGLE_DRIVE_CONNECTION_ID,
        path="saves/slot-pokemon-x-main/version-3/main",
        provider_file_id="1aB3dE5fG7hI9jK1lM3nO5pQ7rS9tU1vW",
    ),
    created_at=datetime(2027, 1, 2, 11, 0, tzinfo=UTC),
    updated_at=datetime(2027, 1, 2, 11, 0, tzinfo=UTC),
)

# A capture whose record exists and whose content has not been uploaded yet.
POKEMON_X_CLIP = StorageFile(
    file_id="file-pokemon-x-clip",
    user_id=USER_ID,
    name="clip-0001.mp4",
    content_type="video/mp4",
    status="awaiting_content",
    location=CloudLocation(
        connection_id=GOOGLE_DRIVE_CONNECTION_ID,
        path="captures/slot-pokemon-x-main/clip-0001.mp4",
        upload_session="https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable&upload_id=ABg5-UxSample",
    ),
    created_at=datetime(2027, 1, 2, 11, 30, tzinfo=UTC),
    updated_at=datetime(2027, 1, 2, 11, 30, tzinfo=UTC),
)

# A file that was created as a copy of a link to cloud storage, while the copy runs.
ANGUNA_CLOUD_COPY = StorageFile(
    file_id="file-anguna-cloud-copy",
    user_id=USER_ID,
    name="Anguna.gba",
    size_bytes=2_097_152,
    status="copying",
    location=CloudLocation(
        connection_id=GOOGLE_DRIVE_CONNECTION_ID,
        path="library/gba/Anguna.gba",
    ),
    transfer=FileTransfer(
        source=LinkLocation(url="https://files.example.org/homebrew/gba/Anguna.gba"),
        destination=CloudLocation(
            connection_id=GOOGLE_DRIVE_CONNECTION_ID,
            path="library/gba/Anguna.gba",
        ),
        delete_source_when_complete=False,
        progress=0.25,
        started_at=datetime(2027, 1, 2, 12, 0, tzinfo=UTC),
    ),
    created_at=datetime(2027, 1, 2, 12, 0, tzinfo=UTC),
    updated_at=datetime(2027, 1, 2, 12, 1, tzinfo=UTC),
)

# A file that is being moved from the debrid service to cloud storage. It stays ready at the debrid service until the move is complete.
# It is in the same torrent as `POKEMON_X_ROM`, so the two share `info_hash`.
POKEMON_Y_ROM = StorageFile(
    file_id="file-pokemon-y-rom",
    user_id=USER_ID,
    name="Pokemon Y (USA).3ds",
    size_bytes=1_778_384_896,
    status="ready",
    location=DebridLocation(
        connection_id=REAL_DEBRID_CONNECTION_ID,
        info_hash=POKEMON_X_INFO_HASH,
        torrent_link=f"magnet:?xt=urn:btih:{POKEMON_X_INFO_HASH}&dn=Pokemon+X+and+Y",
        provider_torrent_id="RD7KQ2XJ4MZTA",
        path_in_torrent="Pokemon X and Y/Pokemon Y (USA).3ds",
    ),
    transfer=FileTransfer(
        source=DebridLocation(
            connection_id=REAL_DEBRID_CONNECTION_ID,
            info_hash=POKEMON_X_INFO_HASH,
            torrent_link=f"magnet:?xt=urn:btih:{POKEMON_X_INFO_HASH}&dn=Pokemon+X+and+Y",
            provider_torrent_id="RD7KQ2XJ4MZTA",
            path_in_torrent="Pokemon X and Y/Pokemon Y (USA).3ds",
        ),
        destination=CloudLocation(
            connection_id=GOOGLE_DRIVE_CONNECTION_ID,
            path="library/3ds/Pokemon Y (USA).3ds",
        ),
        delete_source_when_complete=True,
        progress=0.6,
        started_at=datetime(2027, 1, 2, 12, 30, tzinfo=UTC),
    ),
    created_at=datetime(2027, 1, 2, 9, 0, tzinfo=UTC),
    updated_at=datetime(2027, 1, 2, 12, 34, tzinfo=UTC),
)

# An asset in Gamer's own storage, which belongs to no user.
SNES_LOGO = StorageFile(
    file_id="file-snes-logo",
    user_id=None,
    name="logo.png",
    size_bytes=48_213,
    content_type="image/png",
    status="ready",
    location=InternalLocation(object_key="assets/platforms/snes/logo.png"),
    created_at=datetime(2027, 1, 1, 8, 0, tzinfo=UTC),
    updated_at=datetime(2027, 1, 1, 8, 0, tzinfo=UTC),
)

# Each collection name with the records the collection starts with.
SAMPLES: dict[str, list[BaseModel]] = {
    "storage_files": [
        POKEMON_X_ROM,
        WIND_WAKER_ROM,
        ANGUNA_ROM,
        BROKEN_LINK_ROM,
        POKEMON_X_SAVE,
        POKEMON_X_CLIP,
        ANGUNA_CLOUD_COPY,
        POKEMON_Y_ROM,
        SNES_LOGO,
    ],
}
