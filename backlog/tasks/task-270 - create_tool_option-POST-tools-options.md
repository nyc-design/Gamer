---
id: TASK-270
title: 'create_tool_option: POST /tools/options'
status: To Do
assignee: []
created_date: '2027-01-02T00:01:15Z'
labels:
  - client_api
  - route:tools_pages
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-119
references:
  - services/backend/client_api/app/api/tools_pages_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 270000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_tool_option` in the Tools Pages Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Option Modal: Add an option to a tool the user created: a name, a type of on/off, number, text or choice, the choices and a default
<!-- AC:END -->
