---
id: TASK-112
title: 'update_tool_release: PATCH /tools/releases/{release_id}'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:50Z'
labels:
  - arcade_api
  - route:tools
  - endpoint
milestone: m-0
dependencies:
  - TASK-69
  - TASK-70
references:
  - services/backend/arcade_api/app/api/tools_route.py
  - ./.vnoc/nodes/N4/23T3MW9QZWR8Z6FWTW8CJT1GN4/arcade-api-capabilities.md
ordinal: 112000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`update_tool_release` in the Tools Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Set the launch arguments and environment variables of a release of a tool the user created, for every package or for one
- [ ] #2 Client API: Set the files a release of a tool the user created places inside the emulator's folders, for a tool the emulator loads
<!-- AC:END -->
