---
id: TASK-169
title: 'get_game: GET /games/{game_id}'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:19Z'
labels:
  - client_api
  - route:game_details_page
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-23
  - TASK-34
  - TASK-26
  - TASK-44
  - TASK-49
  - TASK-64
references:
  - services/backend/client_api/app/api/game_details_page_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 169000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`get_game` in the Game Details Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Game Details Page: Game details, releases, DLC, sources, saves, and statuses
- [ ] #2 Game Details Page: Show game / platform / manufacturer assets
- [ ] #3 Game Details Page: Show captures for a game / save slot
- [ ] #4 Game Details Page: List the source entries matched to the game, with their content type
<!-- AC:END -->
