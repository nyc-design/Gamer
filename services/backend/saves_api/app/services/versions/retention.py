"""Compute retention changes without issuing database or storage requests."""

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime

from app.core.runtime import Settings
from app.models.database_models import SaveSlot, SaveVersion


@dataclass(frozen=True)
class RetentionPlan:
    """Write these version updates before checking file candidates for references outside the slot."""

    deleted_versions: tuple[SaveVersion, ...]
    storage_candidates: frozenset[str]


# IMPLEMENTED: plan_retention
def plan_retention(
    slot: SaveSlot,
    versions: Sequence[SaveVersion],
    settings: Settings,
    deleted_at: datetime,
) -> RetentionPlan:
    """Plan soft deletion at `deleted_at` for `slot` using the limits in `settings`. `versions` must include the slot's complete linear history, including deleted parents."""
    # Follow the current version's parents so metadata changes in the same millisecond stay in order.
    by_id = {version.id: version for version in versions if version.slot_id == slot.id}
    if len(by_id) != len(versions):
        raise ValueError("Expected distinct versions from one slot")
    current_id: str | None = slot.current_version_id
    history: list[SaveVersion] = []
    while current_id is not None:
        version = by_id.pop(current_id, None)
        if version is None:
            raise ValueError("Missing or cyclic version history")
        if version.deleted_at is None:
            history.append(version)
        current_id = version.parent_version_id
    if by_id:
        raise ValueError("Expected a single slot's linear history")
    if not history or history[0].id != slot.current_version_id:
        raise ValueError("The current version cannot be deleted")

    # Protect the current version, the newest minimum history and every pinned checkpoint.
    eligible = history[settings.save_min_versions :]

    # Count each stored object once even when restores and clock edits reuse it.
    references: Counter[str] = Counter()
    sizes: dict[str, int] = {}
    for version in history:
        if version.unit is not None:
            file_id = version.unit.storage_file_id
            references[file_id] += 1
            sizes[file_id] = version.unit.size_bytes
    storage_bytes = sum(sizes.values())

    # Mark the oldest eligible versions deleted until both soft limits are met or only protected versions remain.
    updates = []
    candidates = set()
    for version in reversed(eligible):
        if (
            len(history) - len(updates) <= settings.save_max_versions
            and storage_bytes <= settings.save_max_storage_bytes
        ):
            break
        if version.is_pinned:
            continue
        updates.append(
            version.model_copy(
                update={"deleted_at": deleted_at, "updated_at": deleted_at}
            )
        )

        # Only propose a file for cleanup once the last live reference in this slot disappears.
        if version.unit is not None:
            file_id = version.unit.storage_file_id
            references[file_id] -= 1
            if not references[file_id]:
                storage_bytes -= sizes[file_id]
                candidates.add(file_id)
    return RetentionPlan(tuple(updates), frozenset(candidates))
