---
id: TASK-2
title: 'Storage API: contracts'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:14Z'
updated_date: '2027-01-02T02:15:24Z'
labels:
  - storage_api
  - contracts
dependencies:
  - TASK-1
  - TASK-11
references:
  - services/backend/gamer_shared/src/gamer_shared/contracts/storage_contracts/
  - ./.vnoc/nodes/K0/248VSHHYBDFQ0SB9156335HEK0/storage-api-capabilities.md
ordinal: 2000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The request and response classes of the Storage API's endpoints are empty stubs, named after the route functions. The route stubs are already typed with them. An endpoint cannot be outlined until the classes it takes and returns have fields, so every endpoint task of this service depends on this task.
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
