---
id: TASK-21
title: 'Games API: contracts'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:19Z'
updated_date: '2027-01-02T02:15:25Z'
labels:
  - games_api
  - contracts
dependencies:
  - TASK-20
  - TASK-2
references:
  - services/backend/gamer_shared/src/gamer_shared/contracts/games_contracts/
  - ./.vnoc/nodes/0E/6D7NX8CSA97XNV0CEN478MSA0E/games-api-capabilities.md
ordinal: 21000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The request and response classes of the Games API's endpoints are empty stubs, named after the route functions. The route stubs are already typed with them. An endpoint cannot be outlined until the classes it takes and returns have fields, so every endpoint task of this service depends on this task.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Every request and response class has its fields, each with a type and a one-line description
- [ ] #2 A response holds everything each consumer's capability line says it uses the endpoint for
- [ ] #3 No contract exposes a database model directly
- [ ] #4 `generate_clients.py` was rerun and `generate_clients.py --check` passes
- [ ] #5 Only this service's own contract modules are changed
- [ ] #6 The user has agreed to the contracts
<!-- AC:END -->
