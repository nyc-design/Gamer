---
id: TASK-3
title: 'create_file: POST /files'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:14Z'
labels:
  - storage_api
  - route:files
  - endpoint
milestone: m-0
dependencies:
  - TASK-1
  - TASK-2
references:
  - services/backend/storage_api/app/api/files_route.py
  - ./.vnoc/nodes/K0/248VSHHYBDFQ0SB9156335HEK0/storage-api-capabilities.md
ordinal: 3000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_file` in the Files Route of the Storage API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Saves API: Create the storage record of a save file in a user's cloud storage
- [ ] #2 Saves API: Create the storage record of a capture file in a user's cloud storage
- [ ] #3 Games API: Add file(s) from torrent to debrid service
- [ ] #4 Games API: Create the storage record of a file in cloud storage, either for content that is uploaded next or as a copy of a file link or of a current storage file
- [ ] #5 Games API: Add file(s) to storage records from http links
- [ ] #6 Games API: Create the storage record of a game/platform/manufacturer asset
- [ ] #7 Arcade API: Create the storage record of a new emulator package, tool package or firmware file in user's cloud storage
<!-- AC:END -->
