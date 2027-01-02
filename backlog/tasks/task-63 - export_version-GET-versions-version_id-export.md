---
id: TASK-63
title: 'export_version: GET /versions/{version_id}/export'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:33Z'
updated_date: '2027-01-02T06:47:24Z'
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
ordinal: 63000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`export_version` in the Saves Route of the Saves API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Download a save version as it is stored, or converted for a chosen emulator as one raw file or one archive with paths relative to the save root
<!-- AC:END -->
