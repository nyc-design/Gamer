---
id: TASK-151
title: 'Client API: database models'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:10Z'
labels:
  - client_api
  - models
dependencies: []
references:
  - services/backend/client_api/app/models/database_models.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 151000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The classes in `services/backend/client_api/app/models/database_models.py` are empty stubs, one per object label of the Client API's capability note. No endpoint of the Client API can be outlined until its documents have fields, so every endpoint task of this service depends on this task.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Every class has the fields that the capability lines of the note read and write, each with a type and a one-line description
- [ ] #2 Each class has its identifier field and its unique and lookup indexes named
- [ ] #3 The collections in `.likec4/models/database/` have the same names and descriptions as the classes
- [ ] #4 The user has agreed to the models
<!-- AC:END -->
