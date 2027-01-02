---
id: TASK-152
title: 'Client API: contracts'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:10Z'
updated_date: '2027-01-02T02:15:27Z'
labels:
  - client_api
  - contracts
dependencies:
  - TASK-151
  - TASK-21
  - TASK-70
  - TASK-48
  - TASK-11
references:
  - services/backend/client_api/app/models/contracts/
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 152000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The request and response classes of the Client API's endpoints are empty stubs, named after the route functions. The route stubs are already typed with them. An endpoint cannot be outlined until the classes it takes and returns have fields, so every endpoint task of this service depends on this task.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Every request and response class has its fields, each with a type and a one-line description
- [ ] #2 A response holds everything each consumer's capability line says it uses the endpoint for
- [ ] #3 No contract exposes a database model directly
- [ ] #4 Only this service's own contract modules are changed
- [ ] #5 The user has agreed to the contracts
<!-- AC:END -->
