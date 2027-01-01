---
id: TASK-37
title: 'create_library_release: POST /library/releases'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:24Z'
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
ordinal: 37000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_library_release` in the Library Route of the Games API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Add another release of a game from a source entry, an upload, a torrent or a link
- [ ] #2 Client API: Fill the executable path of a new PC release when the data of its store names the executable, and leave it empty otherwise
- [ ] #3 Client API: Add an update to a release, which creates a new release and keeps the release it was added to
- [ ] #4 Client API: Replace a release of a game, keeping the old release until the new one is ready
<!-- AC:END -->
