---
id: TASK-224
title: 'list_arcades: GET /arcades'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:48Z'
labels:
  - client_api
  - route:play_page
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-71
  - TASK-79
references:
  - services/backend/client_api/app/api/play_page_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 224000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`list_arcades` in the Play Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Play Page: Show list of arcades with online status
- [ ] #2 Play Page: Show the active sessions of each arcade when the user expands it
<!-- AC:END -->
