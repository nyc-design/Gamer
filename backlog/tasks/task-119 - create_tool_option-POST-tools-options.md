---
id: TASK-119
title: 'create_tool_option: POST /tools/options'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:53Z'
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
ordinal: 119000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_tool_option` in the Tools Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Add an option to a tool the user created: a name, a type of on/off, number, text or choice, the choices and a default
<!-- AC:END -->
