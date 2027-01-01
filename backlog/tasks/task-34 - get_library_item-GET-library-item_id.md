---
id: TASK-34
title: 'get_library_item: GET /library/{item_id}'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:23Z'
labels:
  - games_api
  - route:library
  - endpoint
milestone: m-0
dependencies:
  - TASK-20
  - TASK-21
references:
  - services/backend/games_api/app/api/library_route.py
  - ./.vnoc/nodes/0E/6D7NX8CSA97XNV0CEN478MSA0E/games-api-capabilities.md
ordinal: 34000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`get_library_item` in the Library Route of the Games API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Game library details with every release and DLC, their files, identification, warnings and addition progress
- [ ] #2 Arcade API: Get a game's library details, to confirm that the user has the game and to read its platform for the Arcade API's own check that a session's games are on one platform
- [ ] #3 Arcade API: Get release type and store IDs of a PC game
- [ ] #4 Arcade API: Check release availability for a game added during a session
<!-- AC:END -->
