---
id: TASK-230
title: 'start_session: POST /session-builder/start'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:51Z'
labels:
  - client_api
  - route:session_builder_page
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-78
references:
  - services/backend/client_api/app/api/session_builder_page_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 230000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`start_session` in the Session Builder Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Session Builder Page: Session start
- [ ] #2 Session Builder Page: Mark one added game as the launch game, which is the game the emulator starts
- [ ] #3 Session Builder Page: Start each game with the release chosen for it
- [ ] #4 Session Builder Page: Require a save slot, existing or new, for the launch game only
<!-- AC:END -->
