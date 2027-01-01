---
id: TASK-62
title: 'update_version: PATCH /versions/{version_id}'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:33Z'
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
ordinal: 62000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`update_version` in the Saves Route of the Saves API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Keep a save version, so automatic pruning skips it, or stop keeping it
<!-- AC:END -->
