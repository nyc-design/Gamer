---
id: TASK-171
title: 'set_game_preferred_release: PUT /games/{game_id}/preferred-release'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:20Z'
labels:
  - client_api
  - route:game_details_page
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-35
references:
  - services/backend/client_api/app/api/game_details_page_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 171000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`set_game_preferred_release` in the Game Details Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Game Details Page: Choose the release that Play launches, or clear the choice so the most recently added release launches
<!-- AC:END -->
