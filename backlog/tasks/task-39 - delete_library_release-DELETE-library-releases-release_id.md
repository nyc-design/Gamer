---
id: TASK-39
title: 'delete_library_release: DELETE /library/releases/{release_id}'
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
ordinal: 39000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`delete_library_release` in the Library Route of the Games API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Delete a release, and its files when no other release or DLC uses them
<!-- AC:END -->
