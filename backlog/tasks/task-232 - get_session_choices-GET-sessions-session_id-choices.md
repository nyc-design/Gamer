---
id: TASK-232
title: 'get_session_choices: GET /sessions/{session_id}/choices'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:53Z'
labels:
  - client_api
  - route:session_management_page
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-34
  - TASK-49
  - TASK-105
  - TASK-122
  - TASK-128
  - TASK-137
  - TASK-138
references:
  - services/backend/client_api/app/api/session_management_page_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 232000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`get_session_choices` in the Session Management Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Session Addition Modal: List the releases of the chosen game that are ready, to choose one, with the preferred release chosen first, or the most recently added release when the game has no preferred one
- [ ] #2 Session Addition Modal: List the save slots of a game of the session, to choose one, a new one or none
- [ ] #3 Session Addition Modal: List the tools that work with the session's emulator, with the options of each
- [ ] #4 Session Configuration Modal: List the controller mappings, hotkey profiles and shaders the session can switch to
- [ ] #5 Session Configuration Modal: Show how many bindings of each hotkey profile work in this session
<!-- AC:END -->
