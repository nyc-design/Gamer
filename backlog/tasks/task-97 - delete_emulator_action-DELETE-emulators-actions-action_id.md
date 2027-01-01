---
id: TASK-97
title: 'delete_emulator_action: DELETE /emulators/actions/{action_id}'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:45Z'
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
ordinal: 97000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`delete_emulator_action` in the Emulators Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Delete an action the user added to an emulator
- [ ] #2 Client API: Remove the hotkey bindings of an action when the action is deleted
<!-- AC:END -->
