---
id: TASK-161
title: 'create_source: POST /sources'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:15Z'
labels:
  - client_api
  - route:sources_page
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-24
references:
  - services/backend/client_api/app/api/sources_page_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 161000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_source` in the Sources Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Source Addition Modal: Add a game source that is a feed in a supported format, by its address
- [ ] #2 Source Addition Modal: Add a game source that is a catalog file in a supported format, by uploading the file
- [ ] #3 Source Addition Modal: Show that a feed or uploaded file is in no supported format, with the list of supported formats
- [ ] #4 Source Addition Modal: Add a game source that is a single link or a torrent, by its address, magnet link or torrent file
- [ ] #5 Source Addition Modal: Show how many entries the new source has, and how many are matched, need review or are unresolved
<!-- AC:END -->
