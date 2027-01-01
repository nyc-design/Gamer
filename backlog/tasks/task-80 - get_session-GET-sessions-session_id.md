---
id: TASK-80
title: 'get_session: GET /sessions/{session_id}'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:39Z'
labels:
  - arcade_api
  - route:sessions
  - endpoint
milestone: m-0
dependencies:
  - TASK-69
  - TASK-70
references:
  - services/backend/arcade_api/app/api/sessions_route.py
  - ./.vnoc/nodes/N4/23T3MW9QZWR8Z6FWTW8CJT1GN4/arcade-api-capabilities.md
ordinal: 80000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`get_session` in the Sessions Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Check session status, including recovering or removing a stale or failed session
- [ ] #2 Client API: Show save version result upon session end
- [ ] #3 Client API: Show Punktfunk connection details
- [ ] #4 Client API: Show what the session runs: its games with the launch game marked, their save slots, the emulator and its release, the tools with their option values, and the configurations
- [ ] #5 Client API: Show status of configuration change during session
- [ ] #6 Client API: Show status of additions to session
- [ ] #7 Client API: List the actions the session's emulator and tools offer, with the parameters of each
- [ ] #8 Client API: List the bindings of the session's hotkey profile that work in the session, which are those whose action the session's emulator or tools offer
- [ ] #9 Client API: Show the error and the end of the log when a command such as launch fails
<!-- AC:END -->
