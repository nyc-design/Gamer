---
id: TASK-237
title: 'list_emulators: GET /emulators'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:55Z'
labels:
  - client_api
  - route:emulator_pages
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-85
references:
  - services/backend/client_api/app/api/emulator_pages_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 237000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`list_emulators` in the Emulator Pages Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Workshop Page: List the emulators Gamer ships a definition for, with whether each has a release
- [ ] #2 Workshop Page: List the runners that start PC games, such as Proton and Steam, which are emulators of the kind runner
<!-- AC:END -->
