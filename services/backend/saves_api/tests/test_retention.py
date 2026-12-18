from datetime import UTC, datetime

import pytest
from gamer_shared.contracts.saves_contracts import (
    CreateSaveSlotRequest,
    UpdateSaveVersionRequest,
)
from pydantic import ValidationError

from app.core.runtime import Settings
from app.models.database_models import FakeTime, SaveSlot, SaveUnit, SaveVersion
from app.services.versions.retention import plan_retention

NOW = datetime(2026, 12, 18, tzinfo=UTC)


def slot(current: str) -> SaveSlot:
    return SaveSlot(
        id="slot",
        created_at=NOW,
        updated_at=NOW,
        user_id="owner",
        scope="game",
        kind="save",
        name="Trainer",
        game_key="game",
        platform="nds",
        current_version_id=current,
    )


def checkpoint(
    identifier: str,
    parent: str | None,
    file_id: str | None = None,
    *,
    pinned: bool = False,
) -> SaveVersion:
    unit = (
        SaveUnit(
            format="native",
            shape="single",
            storage_file_id=file_id,
            size_bytes=100,
            sha256=file_id,
        )
        if file_id
        else None
    )
    return SaveVersion(
        id=identifier,
        slot_id="slot",
        created_at=NOW,
        updated_at=NOW,
        parent_version_id=parent,
        source="initial" if parent is None else "session",
        unit=unit,
        content_digest=file_id,
        is_pinned=pinned,
    )


def test_count_limit_keeps_parents_and_does_not_delete_shared_files():
    initial = checkpoint("initial", None)
    first = checkpoint("first", "initial", "shared")
    second = checkpoint("second", "first", "obsolete")
    restored = checkpoint("restore", "second", "shared").model_copy(
        update={"source": "restore"}
    )
    limits = Settings(SAVE_MIN_VERSIONS=1, SAVE_MAX_VERSIONS=1)
    plan = plan_retention(
        slot("restore"), [second, first, initial, restored], limits, NOW
    )
    assert [version.id for version in plan.deleted_versions] == [
        "initial",
        "first",
        "second",
    ]
    assert all(version.deleted_at == NOW for version in plan.deleted_versions)
    assert plan.deleted_versions[-1].parent_version_id == "first"
    assert restored.parent_version_id == "second"
    assert plan.storage_candidates == {"obsolete"}
    assert first.deleted_at is None
    assert not plan_retention(
        slot("restore"), [*plan.deleted_versions, restored], limits, NOW
    ).deleted_versions


def test_storage_counts_distinct_files_and_respects_pins_and_minimum():
    versions = [
        checkpoint("initial", None),
        checkpoint("one", "initial", "a", pinned=True),
        checkpoint("two", "one", "b"),
        checkpoint("three", "two", "c"),
        checkpoint("four", "three", "c").model_copy(
            update={"source": "clock_change", "fake_time": FakeTime(epoch=NOW)}
        ),
    ]
    limits = Settings(SAVE_MIN_VERSIONS=2, SAVE_MAX_STORAGE_BYTES=300)
    assert not plan_retention(slot("four"), versions, limits, NOW).deleted_versions
    limits.save_max_storage_bytes = 50
    plan = plan_retention(slot("four"), versions, limits, NOW)
    assert [version.id for version in plan.deleted_versions] == ["initial", "two"]
    assert plan.storage_candidates == {"b"}


def test_retention_rejects_broken_history_and_limits():
    with pytest.raises(ValidationError):
        Settings(SAVE_MIN_VERSIONS=3, SAVE_MAX_VERSIONS=2)
    with pytest.raises(ValueError, match="Missing or cyclic"):
        plan_retention(
            slot("one"), [checkpoint("one", "missing", "a")], Settings(), NOW
        )


def test_version_owns_clock_and_slot_owns_playtime():
    initial = checkpoint("initial", None)
    assert initial.unit is None
    assert "user_id" not in initial.model_dump()
    assert "fake_time" not in slot("initial").model_dump()
    with pytest.raises(ValidationError):
        SaveVersion.model_validate({**initial.model_dump(), "source": "upload"})
    with pytest.raises(ValidationError):
        SaveVersion.model_validate({**initial.model_dump(), "content_digest": "digest"})
    with pytest.raises(ValidationError):
        UpdateSaveVersionRequest.model_validate({"is_pinned": True, "fake_time": None})
    with pytest.raises(ValidationError):
        CreateSaveSlotRequest(
            name="State", kind="state", target={"scope": "game", "game_id": "game"}
        )
