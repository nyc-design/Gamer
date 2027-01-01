---
id: TASK-28
title: 'update_source: PATCH /sources/{source_id}'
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
ordinal: 28000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`update_source` in the Sources Route of the Games API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Disable / enable a game source
- [ ] #2 Client API: Change the name, address or catalog file of a game source, and read its entries again when the address or file changed
<!-- AC:END -->
