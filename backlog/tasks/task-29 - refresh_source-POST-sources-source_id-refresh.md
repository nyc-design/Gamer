---
id: TASK-29
title: 'refresh_source: POST /sources/{source_id}/refresh'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:22Z'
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
ordinal: 29000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`refresh_source` in the Sources Route of the Games API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Refresh a game source
- [ ] #2 Client API: Mark an entry as needing review when its game came from a weak title comparison or its content type was guessed from its name
- [ ] #3 Client API: Index an entry that the format gives no file list for as an unlisted pack, with its links and without files
<!-- AC:END -->
