---
id: TASK-50
title: 'create_slot: POST /slots'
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
ordinal: 50000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_slot` in the Saves Route of the Saves API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Create an empty save slot, with a clock mode and a console clock for its first session when the user chose them
- [ ] #2 Client API: Create a save slot for save states, which names the one emulator whose states it holds. A slot keeps its kind and a state slot keeps its emulator, so neither can be changed later
- [ ] #3 Client API: Create a save slot from an uploaded save, which becomes the first version of the branch the slot is pinned to
- [ ] #4 Client API: Create a save slot from the latest version of a branch of another slot, as the start of a new history
<!-- AC:END -->
