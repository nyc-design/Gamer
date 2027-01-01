---
id: TASK-108
title: 'update_tool: PATCH /tools/{tool_id}'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:49Z'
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
ordinal: 108000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`update_tool` in the Tools Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Modify tool settings
- [ ] #2 Client API: Set when a tool runs: before launch, around the emulator, alongside it, or loaded by the emulator
- [ ] #3 Client API: Set the operating systems, platforms, emulators and runners a tool works with
- [ ] #4 Client API: Set the default release of a tool
<!-- AC:END -->
