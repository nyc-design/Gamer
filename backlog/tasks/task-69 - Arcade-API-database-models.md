---
id: TASK-69
title: 'Arcade API: database models'
status: In Progress
assignee:
  - '@feat/arcade-api'
created_date: '2027-01-01T23:59:35Z'
updated_date: '2027-01-02T03:01:05Z'
labels:
  - arcade_api
  - models
dependencies: []
references:
  - services/backend/arcade_api/app/models/database_models.py
  - ./.vnoc/nodes/N4/23T3MW9QZWR8Z6FWTW8CJT1GN4/arcade-api-capabilities.md
  - https://github.com/nyc-design/Gamer/pull/38
ordinal: 69000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The classes in `services/backend/arcade_api/app/models/database_models.py` are empty stubs, one per object label of the Arcade API's capability note. No endpoint of the Arcade API can be outlined until its documents have fields, so every endpoint task of this service depends on this task.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Every class has the fields that the capability lines of the note read and write, each with a type and a one-line description
- [x] #2 Each class has its identifier field and its unique and lookup indexes named
- [x] #3 The collections in `.likec4/models/database/` have the same names and descriptions as the classes
- [ ] #4 The user has agreed to the models
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Models are on branch feat/arcade-api in services/backend/arcade_api/app/models/database/, split by area (draft pull request 38). Waiting for the user's agreement, with five questions: definitions kept in files and not stored; Shader stored by a start job; game and save file lists kept on the session; Arcade.cache_budget_gb has no writer; FirmwareFile.retrobios_version has no reader.
<!-- SECTION:NOTES:END -->
