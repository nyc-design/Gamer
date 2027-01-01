---
id: TASK-79
title: 'list_sessions: GET /sessions'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:38Z'
labels:
  - arcade_api
  - route:sessions
  - endpoint
milestone: m-0
dependencies:
  - TASK-69
  - TASK-70
references:
  - services/backend/arcade_api/app/api/sessions_route.py
  - ./.vnoc/nodes/N4/23T3MW9QZWR8Z6FWTW8CJT1GN4/arcade-api-capabilities.md
ordinal: 79000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`list_sessions` in the Sessions Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: List the user's sessions
- [ ] #2 Client API: Filter the user's sessions by active or past, and by arcade
<!-- AC:END -->
