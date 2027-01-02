---
id: TASK-47
title: 'Saves API: database models'
status: Done
assignee:
  - '@feat/saves-api'
created_date: '2027-01-01T23:59:27Z'
updated_date: '2027-01-02T18:16:04Z'
labels:
  - saves_api
  - models
dependencies: []
references:
  - services/backend/saves_api/app/models/database_models.py
  - ./.vnoc/nodes/PV/6PY4YWDX5P9AS2HDZCEQTXYEPV/saves-api-capabilities.md
  - https://github.com/nyc-design/Gamer/pull/37
ordinal: 47000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The classes in `services/backend/saves_api/app/models/database_models.py` are empty stubs, one per object label of the Saves API's capability note. No endpoint of the Saves API can be outlined until its documents have fields, so every endpoint task of this service depends on this task.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Every class has the fields that the capability lines of the note read and write, each with a type and a one-line description
- [x] #2 Each class has its identifier field and its unique and lookup indexes named
- [x] #3 The collections in `.likec4/models/database/` have the same names and descriptions as the classes
- [x] #4 The user has agreed to the models
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
1. Take the fields from the CAP lines of saves-api-capabilities.md, docs/api-conventions.md rules 15 and 16, and the user's decisions of 2026-12-19 to 2027-01-01.
2. Fill in SaveSlot, SaveVersion, SaveLease and Capture in services/backend/saves_api/app/models/database_models.py, with the embedded models SlotCheckout and SaveFile. Every field gets a type, a description and its Written by and Read by lines. Each class docstring names the identifier and the indexes.
3. Keep the first docstring line of each class equal to its collection's description in .likec4/models/database/saves-database.c4.
4. Run ruff, the service's tests and likec4 validate, push feat/saves-api and open the service's draft pull request.
5. Show the user the models with the open questions and wait for agreement.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2027-01-02: Fields proposed in commit 8a2a4e2 on feat/saves-api (draft pull request 37). ruff and the service's 22 tests pass. The LikeC4 collections are unchanged, and the first docstring line of each class equals its collection's description. Waiting for the user's agreement on the models and on six open questions: files per emulator instead of a stored Sigil unit, the current version derived from pinned_branch_id, game_id plus platform_slug, required_emulator without a slot kind, cumulative play time on the version, and the fields left out because no capability reads them (fake time, slot kind, favourite, tags, session_id, identity hash).

2027-01-02: The user decided that a save under an expired lease starts a side branch whenever another lease holds the slot. Written into rule 16 of docs/api-conventions.md, the capability note, the LikeC4 model, the create_slot_save stub, the SaveVersion docstring and criterion 5 of TASK-54 (commit on feat/saves-api). The six model questions are still open.

2027-01-02: The user rejected storing per-emulator files. A version is stored as one Sigil unit, the title identifier is not stored on the slot, and any file change is a new version. The shared design is in pull request 40 to main; the models are reworked on feat/saves-api after it.

2027-01-02: Models reworked on feat/saves-api: SaveVersion.unit (SaveUnit) replaces the per-emulator files, and SaveLease holds emulator, core, options, profile, RomFacts, save_paths and the checkout archive. ruff and 21 tests pass. Waiting for the user's agreement, with these questions open: current version derived from pinned_branch_id, game_id plus platform_slug, required_emulator without a slot kind, play time on the version, and the left-out fields (fake time, favourite, tags, session_id).

2027-01-02: After the user's review, SaveLease keeps one version identifier (head_version_id) and stores no emulator, ROM facts, save paths or archive. SaveVersion has client (replaces source), console_clock_at and copied_from_version_id. SaveSlot has clock_mode, clock_gap_seconds and next_console_clock_at. RomFacts is no longer a database model. tests/samples.py has sample records. Pull request 43 carries the matching rules 22, 23, 25 and 26.

2027-01-02: The user decided that save states are save slots. SaveSlot.kind (save or state) never changes, SaveUnit.kind gains native, and required_emulator stays stored on the slot. The slot's game stays game_id plus platform_slug. Pull request 44 carries rules 27 and 28.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
SaveSlot, SaveVersion, SaveLease and Capture have their fields in services/backend/saves_api/app/models/database_models.py, with the embedded models SlotCheckout and SaveUnit. A slot has a kind (save or state), the emulator it requires and its clock settings. A version is stored as one unit and names its client, console clock, play time and the version it copies. A lease holds one version identifier, head_version_id. tests/samples.py has sample records for every model. The rules are 15, 16 and 21 to 28 of docs/api-conventions.md (pull requests 40, 43 and 44, all merged). The user agreed to the models on 2027-01-02. is_favorite, tags and session_id were left out.
<!-- SECTION:FINAL_SUMMARY:END -->
