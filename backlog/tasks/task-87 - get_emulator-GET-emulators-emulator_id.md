---
id: TASK-87
title: 'get_emulator: GET /emulators/{emulator_id}'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:41Z'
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
ordinal: 87000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`get_emulator` in the Emulators Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Get emulator details and releases
- [ ] #2 Client API: Show the platforms an emulator runs, with the core and whether the emulator is the default for each
- [ ] #3 Client API: List the actions an emulator offers during play, with the platforms each is limited to, whether it is shipped or added by the user, and whether it is a common action
- [ ] #4 Client API: List the fixed set of settings an emulator's definition offers, with the allowed values, the default and the releases of each
<!-- AC:END -->
