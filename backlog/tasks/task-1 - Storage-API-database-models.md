---
id: TASK-1
title: 'Storage API: database models'
status: In Progress
assignee:
  - '@feat/storage-api'
created_date: '2027-01-01T23:59:14Z'
updated_date: '2027-01-02T08:31:44Z'
labels:
  - storage_api
  - models
dependencies: []
references:
  - services/backend/storage_api/app/models/database_models.py
  - ./.vnoc/nodes/K0/248VSHHYBDFQ0SB9156335HEK0/storage-api-capabilities.md
  - https://github.com/nyc-design/Gamer/pull/39
ordinal: 1000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The classes in `services/backend/storage_api/app/models/database_models.py` are empty stubs, one per object label of the Storage API's capability note. No endpoint of the Storage API can be outlined until its documents have fields, so every endpoint task of this service depends on this task.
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
1. Read the capability note, the third-party note, the user flows for file acquisition and docs/api-conventions.md.
2. Give StorageFile its fields in services/backend/storage_api/app/models/database_models.py, with embedded models for the four kinds of location and for a running copy or move. Name the writers and readers above each field, and the identifier and indexes in the docstring.
3. Keep the first docstring line equal to the description of the storage_files collection in .likec4/models/database/storage-database.c4.
4. Run ruff and the service's tests, commit to feat/storage-api and open the service's draft pull request.
5. Show the user the models and wait for agreement before the contracts (TASK-2).
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
This chat in the Gamer-Agents workspace owns the task. The claim of 2027-01-02 02:58 UTC came from an agent the user started by mistake in another workspace and then stopped; that agent pushed no branch.

The fields are committed to feat/storage-api and are in draft pull request 39. ruff and the service's 9 tests pass. The LikeC4 collection storage_files needed no change, because its name and description already match StorageFile. Waiting for the user's agreement to the models, and to five proposals: Gamer's own storage as a fourth kind of location, a move that keeps file_id, the caller choosing the path, no field for what a file is for, and no content hash.

Rebased feat/storage-api onto main after pull requests 40 and 41, and added nine StorageFile sample records to services/backend/storage_api/tests/samples.py, in the collection storage_files. test_example_database stores them in example_storage_api. The user and connection identifiers (user-ash, connection-ash-google-drive, connection-ash-real-debrid) are defined there until the Credentials API has samples.
<!-- SECTION:NOTES:END -->
