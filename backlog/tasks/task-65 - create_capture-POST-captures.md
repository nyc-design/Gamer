---
id: TASK-65
title: 'create_capture: POST /captures'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:34Z'
labels:
  - saves_api
  - route:captures
  - endpoint
milestone: m-0
dependencies:
  - TASK-47
  - TASK-48
references:
  - services/backend/saves_api/app/api/captures_route.py
  - ./.vnoc/nodes/PV/6PY4YWDX5P9AS2HDZCEQTXYEPV/saves-api-capabilities.md
ordinal: 65000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_capture` in the Captures Route of the Saves API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Arcade API: Add a capture for the session's save slot
<!-- AC:END -->
