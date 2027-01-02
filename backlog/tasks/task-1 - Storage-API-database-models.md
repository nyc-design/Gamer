---
id: TASK-1
title: 'Storage API: database models'
status: In Progress
assignee:
  - '@feat/storage-api'
created_date: '2027-01-01T23:59:14Z'
updated_date: '2027-01-02T02:58:21Z'
labels:
  - storage_api
  - models
dependencies: []
references:
  - services/backend/storage_api/app/models/database_models.py
  - ./.vnoc/nodes/K0/248VSHHYBDFQ0SB9156335HEK0/storage-api-capabilities.md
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
