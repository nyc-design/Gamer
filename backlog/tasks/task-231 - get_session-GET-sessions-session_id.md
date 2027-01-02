---
id: TASK-231
title: 'get_session: GET /sessions/{session_id}'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:52Z'
labels:
  - client_api
  - route:session_management_page
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-80
  - TASK-84
  - TASK-51
references:
  - services/backend/client_api/app/api/session_management_page_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 231000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`get_session` in the Session Management Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Session Management Page: Show session status
- [ ] #2 Session Management Page: Show the games of the session, with the launch game marked
- [ ] #3 Session Management Page: Show the save slot of each game in the session and its latest version
- [ ] #4 Session Management Page: Show the emulator, its release and the tools of the session, with the option values of each tool
- [ ] #5 Session Management Page: Show the emulator configuration, controller mapping, hotkey profile and shader of the session
- [ ] #6 Session Management Page: Show status of configuration change
- [ ] #7 Session Management Page: Show status of additions to session
- [ ] #8 Session Management Page: List the actions the session's emulator and tools offer, with the parameters of each
- [ ] #9 Session Management Page: Show status of actions
- [ ] #10 Session Management Page: List the bindings of the session's hotkey profile that work in this session
- [ ] #11 Session Management Page: Show the error and the end of the log when a command such as launch fails
- [ ] #12 Session Management Page: Show Punktfunk connection details
- [ ] #13 Session Management Page: Show save slot result, which is the new version and its branch
<!-- AC:END -->
