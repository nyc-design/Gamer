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
    """Returns the versions of `slot` to mark deleted and the files that then have no live version in the slot. `versions` is every version record of the slot, including the ones already marked deleted. `settings` holds the limits on the number of versions and on stored bytes. `deleted_at` is the time written on each version that the plan deletes."""
    by_id = {version.id: version for version in versions if version.slot_id == slot.id}
    if len(by_id) != len(versions):
        raise ValueError("Expected distinct versions from one slot")
    current = by_id.get(slot.current_version_id)
    if current is None or current.deleted_at is not None:
        raise ValueError("The current version is missing or deleted")

    # A version is always newer than its parent, so the number of ancestors orders two versions on one branch that were created in the same millisecond.
    ancestor_counts: dict[str, int] = {}
    for version in versions:
        branch: list[str] = []
        ancestor_id: str | None = version.id
        while ancestor_id is not None and ancestor_id not in ancestor_counts:
            if ancestor_id not in by_id or ancestor_id in branch:
                raise ValueError("Missing or cyclic version history")
            branch.append(ancestor_id)
            ancestor_id = by_id[ancestor_id].parent_version_id
        first_count = 0 if ancestor_id is None else ancestor_counts[ancestor_id] + 1
        for ancestor_count, branch_id in enumerate(reversed(branch), first_count):
            ancestor_counts[branch_id] = ancestor_count

    # The history can branch, because the user can make an older version current again. So order every live version of the slot by time, newest first.
    history = sorted(
        (version for version in versions if version.deleted_at is None),
        key=lambda version: (
            version.created_at,
            ancestor_counts[version.id],
            version.id,
        ),
        reverse=True,
    )

    # Protect the newest minimum history, every pinned version, the current version wherever it is in the history, and the branches the user has not decided about yet.
    kept_ids = {current.id, *slot.branch_version_ids}
    eligible = [
        version
        for version in history[settings.save_min_versions :]
        if version.id not in kept_ids and not version.is_pinned
    ]

    # Count each stored object once even when copies and clock edits reuse it.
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
