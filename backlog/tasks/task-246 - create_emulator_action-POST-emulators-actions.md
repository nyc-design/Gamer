---
id: TASK-246
title: 'create_emulator_action: POST /emulators/actions'
status: To Do
assignee: []
created_date: '2027-01-02T00:01:01Z'
labels:
  - client_api
  - route:emulator_pages
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-95
references:
  - services/backend/client_api/app/api/emulator_pages_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 246000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_emulator_action` in the Emulator Pages Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Action Modal: Add an action to an emulator, next to the actions Gamer ships, as a key press with modifiers or a command
- [ ] #2 Action Modal: Reject an action whose name one of Gamer's actions uses, or whose key one of Gamer's action triggers uses
<!-- AC:END -->
