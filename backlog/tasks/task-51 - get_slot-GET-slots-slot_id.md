---
id: TASK-51
title: 'get_slot: GET /slots/{slot_id}'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:29Z'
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
ordinal: 51000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`get_slot` in the Saves Route of the Saves API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Show save slot details
- [ ] #2 Client API: Show the clock settings of a save slot, which are the clock mode, the gap of the paused mode and the console clock set for the next session
- [ ] #3 Client API: List the branches of a save slot with its details, each with its identifier, its latest version, the version it split off after, whether it is ended and whether the slot is pinned to it. A branch is not stored: it is the versions that carry its identifier plus the versions they grew out of
<!-- AC:END -->
