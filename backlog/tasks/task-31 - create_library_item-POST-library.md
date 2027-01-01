---
id: TASK-31
title: 'create_library_item: POST /library'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:22Z'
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
ordinal: 31000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_library_item` in the Library Route of the Games API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Game addition, which adds the game to the library with its first release
- [ ] #2 Client API: Fill the executable path of the first release of a PC game when the data of its store names the executable, and leave it empty otherwise
<!-- AC:END -->
