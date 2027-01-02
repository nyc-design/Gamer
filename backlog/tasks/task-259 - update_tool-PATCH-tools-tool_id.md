---
id: TASK-259
title: 'update_tool: PATCH /tools/{tool_id}'
status: To Do
assignee: []
created_date: '2027-01-02T00:01:08Z'
labels:
  - client_api
  - route:tools_pages
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-108
references:
  - services/backend/client_api/app/api/tools_pages_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 259000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`update_tool` in the Tools Pages Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Tool Details Page: Modify tool settings
- [ ] #2 Tool Details Page: Set when the tool runs: before launch, around the emulator, alongside it, or loaded by the emulator
- [ ] #3 Tool Details Page: Set the operating systems, platforms, emulators and runners the tool works with
- [ ] #4 Tool Details Page: Set the default release of the tool
<!-- AC:END -->
