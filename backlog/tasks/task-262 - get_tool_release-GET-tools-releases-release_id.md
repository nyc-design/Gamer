---
id: TASK-262
title: 'get_tool_release: GET /tools/releases/{release_id}'
status: To Do
assignee: []
created_date: '2027-01-02T00:01:10Z'
labels:
  - client_api
  - route:tools_pages
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-111
references:
  - services/backend/client_api/app/api/tools_pages_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 262000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`get_tool_release` in the Tools Pages Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Tool Release Modal: Show a release with its packages for each operating system and CPU
- [ ] #2 Tool Release Modal: Show the launch command of a release and the placeholders it can use
- [ ] #3 Tool Release Modal: List the tool's options as placeholders for the launch command
<!-- AC:END -->
