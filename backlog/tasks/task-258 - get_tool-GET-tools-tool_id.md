---
id: TASK-258
title: 'get_tool: GET /tools/{tool_id}'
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
  - TASK-107
references:
  - services/backend/client_api/app/api/tools_pages_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 258000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`get_tool` in the Tools Pages Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Tool Details Page: Show tool details and releases
- [ ] #2 Tool Details Page: Show a tool Gamer ships as read-only, because only a tool the user created can be changed
- [ ] #3 Tool Details Page: List the options of the tool, which are the values the user chooses for the tool in the Session Builder
- [ ] #4 Tool Details Page: Warn about an option that no release's launch command uses
- [ ] #5 Tool Details Page: List the actions of the tool, each as a key press or a command
<!-- AC:END -->
