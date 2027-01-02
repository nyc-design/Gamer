---
id: TASK-58
title: 'create_branch: POST /branches'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:31Z'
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
ordinal: 58000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_branch` in the Saves Route of the Saves API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Restore the older version named in the request as a new branch. The Saves API makes a copy of the version with a new identifier and the same parent, and the copy is the first version of the new branch, so the branch the version came from keeps every version. The copy names the version it copies, and has its console clock and play time
- [ ] #2 Client API: Reject restoring a version while its slot is checked out
<!-- AC:END -->
