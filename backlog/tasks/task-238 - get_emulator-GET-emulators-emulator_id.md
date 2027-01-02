---
id: TASK-238
title: 'get_emulator: GET /emulators/{emulator_id}'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:56Z'
labels:
  - client_api
  - route:emulator_pages
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-87
  - TASK-102
  - TASK-86
references:
  - services/backend/client_api/app/api/emulator_pages_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 238000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`get_emulator` in the Emulator Pages Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Emulator Details Page: Show emulator details and releases
- [ ] #2 Emulator Details Page: Show the platforms the emulator runs, with the core and whether the emulator is the default for each
- [ ] #3 Emulator Details Page: List the actions the emulator offers during play, such as save state, with the platforms each is limited to
- [ ] #4 Emulator Details Page: Mark which actions Gamer ships and which the user added
- [ ] #5 Emulator Details Page: Mark which shipped actions are common actions, which a hotkey profile binds once for every emulator
- [ ] #6 Emulator Details Page: List required and added firmware files
- [ ] #7 Emulator Details Page: List emulator configurations
<!-- AC:END -->
