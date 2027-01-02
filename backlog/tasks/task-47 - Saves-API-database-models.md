---
id: TASK-47
title: 'Saves API: database models'
status: In Progress
assignee:
  - '@feat/saves-api'
created_date: '2027-01-01T23:59:27Z'
updated_date: '2027-01-02T17:34:07Z'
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
- [ ] #1 Every class has the fields that the capability lines of the note read and write, each with a type and a one-line description
- [ ] #2 Each class has its identifier field and its unique and lookup indexes named
- [ ] #3 The collections in `.likec4/models/database/` have the same names and descriptions as the classes
- [ ] #4 The user has agreed to the models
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
2027-01-02: After the user's review, SaveLease keeps one version identifier (head_version_id) and stores no emulator, ROM facts, save paths or archive. SaveVersion has client (replaces source), console_clock_at and copied_from_version_id. SaveSlot has clock_mode, clock_gap_seconds and next_console_clock_at. RomFacts is no longer a database model. tests/samples.py has sample records. Pull request 43 carries the matching rules 22, 23, 25 and 26.
<!-- SECTION:NOTES:END -->
