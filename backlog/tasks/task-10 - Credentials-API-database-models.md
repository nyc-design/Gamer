---
id: TASK-10
title: 'Credentials API: database models'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:16Z'
labels:
  - credentials_api
  - models
dependencies: []
references:
  - services/backend/credentials_api/app/models/database_models.py
  - ./.vnoc/nodes/W2/1Y09JT6Y2E8WEKDWATMR4BDYW2/credentials-api-capabilities.md
ordinal: 10000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The classes in `services/backend/credentials_api/app/models/database_models.py` are empty stubs, one per object label of the Credentials API's capability note. No endpoint of the Credentials API can be outlined until its documents have fields, so every endpoint task of this service depends on this task.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Every class has the fields that the capability lines of the note read and write, each with a type and a one-line description
- [ ] #2 Each class has its identifier field and its unique and lookup indexes named
- [ ] #3 The collections in `.likec4/models/database/` have the same names and descriptions as the classes
- [ ] #4 The user has agreed to the models
<!-- AC:END -->
