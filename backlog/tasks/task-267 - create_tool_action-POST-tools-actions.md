---
id: TASK-267
title: 'create_tool_action: POST /tools/actions'
status: To Do
assignee: []
created_date: '2027-01-02T00:01:13Z'
labels:
  - client_api
  - route:tools_pages
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-116
references:
  - services/backend/client_api/app/api/tools_pages_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 267000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_tool_action` in the Tools Pages Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Action Modal: Add an action to a tool the user created, as a key press with modifiers or a command with parameters
- [ ] #2 Action Modal: Choose the window a tool's key press goes to, the emulator's or the tool's own
- [ ] #3 Action Modal: Reject an action whose name the tool already uses
<!-- AC:END -->
