---
id: TASK-49
title: 'list_slots: GET /slots'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:28Z'
labels:
  - saves_api
  - route:saves
  - endpoint
milestone: m-0
dependencies:
  - TASK-47
  - TASK-48
references:
  - services/backend/saves_api/app/api/saves_route.py
  - ./.vnoc/nodes/PV/6PY4YWDX5P9AS2HDZCEQTXYEPV/saves-api-capabilities.md
ordinal: 49000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`list_slots` in the Saves Route of the Saves API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: List save slots for a game, with current version, its play time and console clock, and checkout status
- [ ] #2 Client API: List the save slots of a game with the kind of each, save or save state, so the two are shown apart, and with the emulator a slot requires when its saves load in one emulator only
<!-- AC:END -->
