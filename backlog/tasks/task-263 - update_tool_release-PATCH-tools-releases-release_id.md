---
id: TASK-263
title: 'update_tool_release: PATCH /tools/releases/{release_id}'
status: To Do
assignee: []
created_date: '2027-01-02T00:01:11Z'
labels:
  - client_api
  - route:tools_pages
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-112
references:
  - services/backend/client_api/app/api/tools_pages_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 263000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`update_tool_release` in the Tools Pages Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Tool Release Modal: Set the launch arguments and environment variables of a release of a tool the user created, for every package or for one
- [ ] #2 Tool Release Modal: Set the files a release of a tool the user created places inside the emulator's folders, for a tool the emulator loads
<!-- AC:END -->
