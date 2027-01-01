---
id: TASK-43
title: 'resolve_library_file: GET /library/files/{file_id}/resolve'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:26Z'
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
ordinal: 43000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`resolve_library_file` in the Library Route of the Games API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Resolve the download link of a file of a release or a DLC, so that a user can download the file
- [ ] #2 Arcade API: Resolve the download link of a game file, at the moment the session WebDAV reads the file
<!-- AC:END -->
