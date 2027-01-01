---
id: TASK-107
title: 'get_tool: GET /tools/{tool_id}'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:48Z'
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
ordinal: 107000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`get_tool` in the Tools Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Show tool details and releases
- [ ] #2 Client API: Show whether a tool is shipped, and so cannot be changed
- [ ] #3 Client API: List the options of a tool, and which of them no release's launch command uses
- [ ] #4 Client API: List the actions of a tool, each as a key press or a command
<!-- AC:END -->
