"""Sample records of the Saves API, which its tests and the database `example_saves_api` use.

Write one realistic record per database model as a constant, such as `POKEMON_X = Game(...)`, and list it in `SAMPLES`. A record that names something of another service uses the identifier from that service's `tests/samples.py`.

The records tell three stories.

Pokémon Emerald has a slot with two branches. The user uploaded a save (version 1). A first session checked the slot out and saved version 2, and then lost its connection, so its lease expired. A second session checked the slot out and saved version 3. The first session then came back and saved under its expired lease. Version 2 already had a child and another lease held the slot, so that late save started a side branch. The game also has a second slot that is still empty.

Pokémon X has a slot with one save, made by a session that has released its lease. Its save is a folder, and its ROM facts carry a title identifier.

Digimon Story Cyber Sleuth is a PC game, whose save is a ZIP of save folders that the user uploaded.
"""

from datetime import UTC, datetime

from pydantic import BaseModel

from app.models.database_models import (
    Capture,
    RomFacts,
    SaveLease,
    SaveSlot,
    SaveUnit,
    SaveVersion,
    SlotCheckout,
)

# Identifiers of other services. Their `tests/samples.py` have no records yet, so these are placeholders to replace with the constants of those files.
USER_ID = "user-ash"
POKEMON_EMERALD_GAME_ID = "game-pokemon-emerald"
POKEMON_X_GAME_ID = "game-pokemon-x"
DIGIMON_CYBER_SLEUTH_GAME_ID = "game-digimon-story-cyber-sleuth"

POKEMON_EMERALD_ROM = RomFacts(
    file_name="Pokemon - Emerald Version (USA, Europe).gba",
)

POKEMON_X_ROM = RomFacts(
    file_name="Pokemon X (USA) (En,Ja,Fr,De,Es,It,Ko).3ds",
    title_id="0004000000055D00",
    save_id="00040000/00055d00",
)

# --- Pokémon Emerald: one slot with two branches, and one empty slot ---

EMERALD_UPLOADED_VERSION = SaveVersion(
    version_id="version-emerald-1",
    slot_id="slot-emerald-main",
    parent_version_id=None,
    branch_id="version-emerald-1",
    version_number=1,
    source="upload",
    emulator=None,
    unit=SaveUnit(
        kind="sigil",
        shape="single",
        file_name="save.sram",
        size_bytes=131072,
        content_hash="5f1d2a7c9be04c3386a1d4f0e2b7c915",
        storage_file_id="file-emerald-version-1",
    ),
    total_play_time_seconds=0,
    # The stored file is gone, because version 1 is neither kept nor the latest of its branch.
    pruned_at=datetime(2027, 1, 2, 3, 0, tzinfo=UTC),
    created_at=datetime(2026, 12, 28, 18, 0, tzinfo=UTC),
)

EMERALD_FIRST_SESSION_VERSION = SaveVersion(
    version_id="version-emerald-2",
    slot_id="slot-emerald-main",
    parent_version_id="version-emerald-1",
    branch_id="version-emerald-1",
    version_number=2,
    source="session",
    emulator="mgba",
    emulator_version="0.10.5",
    unit=SaveUnit(
        kind="sigil",
        shape="single",
        file_name="save.sram",
        size_bytes=131072,
        content_hash="a3c49e0b17d84f52b6e8c0d3f9a15e27",
        storage_file_id="file-emerald-version-2",
    ),
    total_play_time_seconds=2400,
    is_kept=True,
    created_at=datetime(2027, 1, 1, 14, 40, tzinfo=UTC),
)

EMERALD_SECOND_SESSION_VERSION = SaveVersion(
    version_id="version-emerald-3",
    slot_id="slot-emerald-main",
    parent_version_id="version-emerald-2",
    # The first child of version 2, so it stays on the branch of version 2.
    branch_id="version-emerald-1",
    version_number=3,
    source="session",
    emulator="mgba",
    emulator_version="0.10.5",
    unit=SaveUnit(
        kind="sigil",
        shape="single",
        file_name="save.sram",
        size_bytes=131072,
        content_hash="0e7b6d15c2a948f1934d7a8b5c60f2e4",
        storage_file_id="file-emerald-version-3",
    ),
    total_play_time_seconds=5100,
    created_at=datetime(2027, 1, 1, 16, 45, tzinfo=UTC),
)

EMERALD_LATE_SAVE_VERSION = SaveVersion(
    version_id="version-emerald-late",
    slot_id="slot-emerald-main",
    parent_version_id="version-emerald-2",
    # Saved under the expired lease while another lease held the slot, so it is on a branch named after itself.
    branch_id="version-emerald-late",
    version_number=3,
    source="session",
    emulator="mgba",
    emulator_version="0.10.5",
    unit=SaveUnit(
        kind="sigil",
        shape="single",
        file_name="save.sram",
        size_bytes=131072,
        content_hash="d82f40a16e3b4c7590b1e5f7a2c38d06",
        storage_file_id="file-emerald-version-late",
    ),
    total_play_time_seconds=3000,
    created_at=datetime(2027, 1, 1, 16, 50, tzinfo=UTC),
)

EMERALD_EXPIRED_LEASE = SaveLease(
    lease_id="lease-emerald-first-session",
    slot_id="slot-emerald-main",
    user_id=USER_ID,
    emulator="mgba",
    rom=POKEMON_EMERALD_ROM,
    save_paths=["Pokemon - Emerald Version (USA, Europe).sav"],
    # The lease expired and was never released, so its archive has not been deleted.
    archive_storage_file_id="file-emerald-checkout-first-session",
    base_version_id="version-emerald-1",
    latest_version_id="version-emerald-late",
)

EMERALD_CURRENT_LEASE = SaveLease(
    lease_id="lease-emerald-second-session",
    slot_id="slot-emerald-main",
    user_id=USER_ID,
    emulator="mgba",
    rom=POKEMON_EMERALD_ROM,
    save_paths=["Pokemon - Emerald Version (USA, Europe).sav"],
    archive_storage_file_id="file-emerald-checkout-second-session",
    base_version_id="version-emerald-2",
    latest_version_id="version-emerald-3",
)

EMERALD_MAIN_SLOT = SaveSlot(
    slot_id="slot-emerald-main",
    user_id=USER_ID,
    game_id=POKEMON_EMERALD_GAME_ID,
    platform_slug="gba",
    name="Main playthrough",
    pinned_branch_id="version-emerald-1",
    checkout=SlotCheckout(
        lease_id="lease-emerald-second-session",
        expires_at=datetime(2027, 1, 1, 17, 15, tzinfo=UTC),
    ),
    created_at=datetime(2026, 12, 28, 18, 0, tzinfo=UTC),
)

EMERALD_EMPTY_SLOT = SaveSlot(
    slot_id="slot-emerald-nuzlocke",
    user_id=USER_ID,
    game_id=POKEMON_EMERALD_GAME_ID,
    platform_slug="gba",
    name="Nuzlocke",
    created_at=datetime(2027, 1, 1, 20, 0, tzinfo=UTC),
)

EMERALD_SCREENSHOT = Capture(
    capture_id="capture-emerald-screenshot",
    user_id=USER_ID,
    game_id=POKEMON_EMERALD_GAME_ID,
    slot_id="slot-emerald-main",
    kind="screenshot",
    name="First gym badge",
    caption="Beat Roxanne with only a Mudkip.",
    storage_file_id="file-emerald-screenshot",
    size_bytes=48213,
    created_at=datetime(2027, 1, 1, 14, 32, tzinfo=UTC),
)

EMERALD_VIDEO = Capture(
    capture_id="capture-emerald-video",
    user_id=USER_ID,
    game_id=POKEMON_EMERALD_GAME_ID,
    slot_id="slot-emerald-main",
    kind="video",
    name="clip-0001.mp4",
    storage_file_id="file-emerald-video",
    size_bytes=6291456,
    duration_seconds=30.0,
    created_at=datetime(2027, 1, 1, 16, 41, tzinfo=UTC),
)

# --- Pokémon X: a folder save, made under a lease that was released ---

POKEMON_X_VERSION = SaveVersion(
    version_id="version-pokemon-x-1",
    slot_id="slot-pokemon-x-main",
    parent_version_id=None,
    branch_id="version-pokemon-x-1",
    version_number=1,
    source="session",
    emulator="azahar",
    emulator_version="2123.3",
    unit=SaveUnit(
        kind="sigil",
        shape="folder",
        file_name="0004000000055D00.zip",
        size_bytes=421888,
        content_hash="7c05e9b3a41f4d62a8f3c6d10b97e5a8",
        storage_file_id="file-pokemon-x-version-1",
    ),
    total_play_time_seconds=3600,
    created_at=datetime(2026, 12, 30, 21, 0, tzinfo=UTC),
)

POKEMON_X_RELEASED_LEASE = SaveLease(
    lease_id="lease-pokemon-x-session",
    slot_id="slot-pokemon-x-main",
    user_id=USER_ID,
    emulator="azahar",
    rom=POKEMON_X_ROM,
    save_paths=[
        "sdmc/Nintendo 3DS/00000000000000000000000000000000/00000000000000000000000000000000/title/00040000/00055d00/data/00000001"
    ],
    # The slot was empty at checkout, so there was no archive and no base version.
    archive_storage_file_id=None,
    base_version_id=None,
    latest_version_id="version-pokemon-x-1",
    released_at=datetime(2026, 12, 30, 21, 5, tzinfo=UTC),
)

POKEMON_X_SLOT = SaveSlot(
    slot_id="slot-pokemon-x-main",
    user_id=USER_ID,
    game_id=POKEMON_X_GAME_ID,
    platform_slug="3ds",
    name="Main playthrough",
    pinned_branch_id="version-pokemon-x-1",
    created_at=datetime(2026, 12, 30, 20, 0, tzinfo=UTC),
)

# --- Digimon Story Cyber Sleuth: a PC save, uploaded as a ZIP of save folders ---

DIGIMON_UPLOADED_VERSION = SaveVersion(
    version_id="version-digimon-1",
    slot_id="slot-digimon-main",
    parent_version_id=None,
    branch_id="version-digimon-1",
    version_number=1,
    source="upload",
    unit=SaveUnit(
        kind="pc",
        shape="folder",
        file_name="save.zip",
        size_bytes=2359296,
        content_hash="b94a1f6d03c74e8891d2a7e5f06c3b1d",
        storage_file_id="file-digimon-version-1",
    ),
    created_at=datetime(2026, 12, 29, 9, 30, tzinfo=UTC),
)

DIGIMON_SLOT = SaveSlot(
    slot_id="slot-digimon-main",
    user_id=USER_ID,
    game_id=DIGIMON_CYBER_SLEUTH_GAME_ID,
    platform_slug="win",
    name="Cyber Sleuth story",
    pinned_branch_id="version-digimon-1",
    created_at=datetime(2026, 12, 29, 9, 30, tzinfo=UTC),
)

# Each collection name with the records the collection starts with.
SAMPLES: dict[str, list[BaseModel]] = {
    "save_slots": [
        EMERALD_MAIN_SLOT,
        EMERALD_EMPTY_SLOT,
        POKEMON_X_SLOT,
        DIGIMON_SLOT,
    ],
    "save_versions": [
        EMERALD_UPLOADED_VERSION,
        EMERALD_FIRST_SESSION_VERSION,
        EMERALD_SECOND_SESSION_VERSION,
        EMERALD_LATE_SAVE_VERSION,
        POKEMON_X_VERSION,
        DIGIMON_UPLOADED_VERSION,
    ],
    "save_leases": [
        EMERALD_EXPIRED_LEASE,
        EMERALD_CURRENT_LEASE,
        POKEMON_X_RELEASED_LEASE,
    ],
    "captures": [EMERALD_SCREENSHOT, EMERALD_VIDEO],
}
