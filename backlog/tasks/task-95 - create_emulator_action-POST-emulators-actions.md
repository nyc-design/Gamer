---
id: TASK-95
title: 'create_emulator_action: POST /emulators/actions'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:44Z'
labels:
  - arcade_api
  - route:emulators
  - endpoint
milestone: m-0
dependencies:
  - TASK-69
  - TASK-70
references:
  - services/backend/arcade_api/app/api/emulators_route.py
  - ./.vnoc/nodes/N4/23T3MW9QZWR8Z6FWTW8CJT1GN4/arcade-api-capabilities.md
ordinal: 95000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_emulator_action` in the Emulators Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Add an action to an emulator as a key press with modifiers or a command
- [ ] #2 Client API: Reject an action whose name a shipped action uses, or whose key a shipped action trigger uses
<!-- AC:END -->
