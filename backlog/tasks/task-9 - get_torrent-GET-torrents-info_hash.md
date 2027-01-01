---
id: TASK-9
title: 'get_torrent: GET /torrents/{info_hash}'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:16Z'
labels:
  - storage_api
  - route:torrents
  - endpoint
milestone: m-0
dependencies:
  - TASK-1
  - TASK-2
references:
  - services/backend/storage_api/app/api/torrents_route.py
  - ./.vnoc/nodes/K0/248VSHHYBDFQ0SB9156335HEK0/storage-api-capabilities.md
ordinal: 9000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`get_torrent` in the Torrents Route of the Storage API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Games API: Check if a torrent is cached
<!-- AC:END -->
