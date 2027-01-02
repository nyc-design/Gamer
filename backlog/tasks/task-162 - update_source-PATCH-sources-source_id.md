---
id: TASK-162
title: 'update_source: PATCH /sources/{source_id}'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:15Z'
labels:
  - client_api
  - route:sources_page
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-28
references:
  - services/backend/client_api/app/api/sources_page_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 162000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`update_source` in the Sources Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Source Addition Modal: Change the name, address or catalog file of a game source, and show the entry counts again when the address or file changed
<!-- AC:END -->
