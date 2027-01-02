---
id: TASK-52
title: 'update_slot: PATCH /slots/{slot_id}'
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
ordinal: 52000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`update_slot` in the Saves Route of the Saves API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Rename a save slot
- [ ] #2 Client API: Set how the console clock of a save slot moves between sessions. With real the emulator uses the real clock. With paused the clock stops between sessions, so a session starts at the clock of the version it loads plus a gap the user sets. With running the clock keeps going, so a session starts at that clock plus the real time since the version was saved
- [ ] #3 Client API: Set the console clock the next session starts at, to begin a playthrough on a chosen date or to jump to one, or remove it
- [ ] #4 Client API: Pin a save slot to another branch, named by its branch identifier. A slot is pinned to a whole branch and never to an older version of one, so its current version is always the latest version of the pinned branch
- [ ] #5 Client API: Reject a change of the pinned branch or version while the slot is checked out
<!-- AC:END -->
