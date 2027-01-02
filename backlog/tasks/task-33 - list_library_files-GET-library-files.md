---
id: TASK-33
title: 'list_library_files: GET /library/files'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:23Z'
updated_date: '2027-01-02T06:47:25Z'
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
ordinal: 33000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`list_library_files` in the Library Route of the Games API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Arcade API: List the files a session launches for the library item given in the query, with their sizes, relative paths and roles for the session WebDAV, which are the files of the release named in the query, or of the preferred or most recently added release when the query names none, the compatible DLC and a generated playlist for a multi-disc game
- [ ] #2 Arcade API: Get the ROM facts of the release with its files, to pass them on to the Saves API when a save slot is checked out (TASK-307)
<!-- AC:END -->
