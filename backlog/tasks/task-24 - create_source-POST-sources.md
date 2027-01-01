---
id: TASK-24
title: 'create_source: POST /sources'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:20Z'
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
ordinal: 24000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_source` in the Sources Route of the Games API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Add game source from a feed or an uploaded catalog file in a supported format, a link or a torrent
- [ ] #2 Client API: Recognise the format of a feed or uploaded file from its content, and reject one in no supported format with the list of supported formats
- [ ] #3 Client API: Report how many entries a new source has, and how many are matched, need review or are unresolved
<!-- AC:END -->
