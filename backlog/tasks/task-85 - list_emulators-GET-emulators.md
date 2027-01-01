---
id: TASK-85
title: 'list_emulators: GET /emulators'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:40Z'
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
ordinal: 85000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`list_emulators` in the Emulators Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: List emulators
- [ ] #2 Client API: List the runners that start PC games, such as Proton and Steam, with their releases. A runner is an emulator whose kind is runner, and the list can be filtered by kind
<!-- AC:END -->
