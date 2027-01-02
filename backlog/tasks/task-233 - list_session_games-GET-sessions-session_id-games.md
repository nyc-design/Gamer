---
id: TASK-233
title: 'list_session_games: GET /sessions/{session_id}/games'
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
  - TASK-32
references:
  - services/backend/client_api/app/api/session_management_page_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 233000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`list_session_games` in the Session Management Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Session Addition Modal: Search the library as the user types, for a game to add to the running session
<!-- AC:END -->
