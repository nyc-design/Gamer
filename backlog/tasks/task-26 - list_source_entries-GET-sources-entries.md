---
id: TASK-26
title: 'list_source_entries: GET /sources/entries'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:21Z'
labels:
  - games_api
  - route:sources
  - endpoint
milestone: m-0
dependencies:
  - TASK-20
  - TASK-21
references:
  - services/backend/games_api/app/api/sources_route.py
  - ./.vnoc/nodes/0E/6D7NX8CSA97XNV0CEN478MSA0E/games-api-capabilities.md
ordinal: 26000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`list_source_entries` in the Sources Route of the Games API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Search the entries of all game sources
- [ ] #2 Client API: Search the entries of one game source
- [ ] #3 Client API: Filter source entries by match status
- [ ] #4 Client API: List available sources for a game
- [ ] #5 Client API: List available sources for an update or a DLC of a game
<!-- AC:END -->
