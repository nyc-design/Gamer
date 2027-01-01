---
id: TASK-38
title: 'update_library_release: PATCH /library/releases/{release_id}'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:25Z'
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
ordinal: 38000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`update_library_release` in the Library Route of the Games API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Correct the identification of a release
- [ ] #2 Client API: Set the executable path of a PC release to one of its files
- [ ] #3 Client API: Move the storage location of a release
- [ ] #4 Client API: Dismiss identification warnings of a release
<!-- AC:END -->
