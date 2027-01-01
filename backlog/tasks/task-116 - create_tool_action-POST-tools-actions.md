---
id: TASK-116
title: 'create_tool_action: POST /tools/actions'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:52Z'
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
ordinal: 116000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_tool_action` in the Tools Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Add an action to a tool the user created, as a key press with modifiers and a target window, or a command with parameters
- [ ] #2 Client API: Reject an action whose name the tool already uses
<!-- AC:END -->
