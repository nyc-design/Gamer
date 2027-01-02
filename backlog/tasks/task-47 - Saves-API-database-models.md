---
id: TASK-47
title: 'Saves API: database models'
status: In Progress
assignee:
  - '@feat/saves-api'
created_date: '2027-01-01T23:59:27Z'
updated_date: '2027-01-02T02:55:22Z'
labels:
  - saves_api
  - models
dependencies: []
references:
  - services/backend/saves_api/app/models/database_models.py
  - ./.vnoc/nodes/PV/6PY4YWDX5P9AS2HDZCEQTXYEPV/saves-api-capabilities.md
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
