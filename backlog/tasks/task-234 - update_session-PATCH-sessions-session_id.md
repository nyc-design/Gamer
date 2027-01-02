---
id: TASK-234
title: 'update_session: PATCH /sessions/{session_id}'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:54Z'
labels:
  - client_api
  - route:session_management_page
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-82
references:
  - services/backend/client_api/app/api/session_management_page_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 234000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`update_session` in the Session Management Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Session Addition Modal: Add a game to the running session, with the release chosen for it and a save slot or none
- [ ] #2 Session Addition Modal: Give a save slot to a game of the session that has none
- [ ] #3 Session Addition Modal: Add a tool to the running session, with its option values
- [ ] #4 Session Configuration Modal: Change controls, hotkeys, or shaders during session
<!-- AC:END -->
