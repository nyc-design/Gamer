---
id: TASK-8
title: 'delete_file: DELETE /files/{file_id}'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:16Z'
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
ordinal: 8000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`delete_file` in the Files Route of the Storage API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Saves API: Delete save file from user's cloud storage
- [ ] #2 Saves API: Delete capture file from a user's cloud storage
- [ ] #3 Games API: Delete files
- [ ] #4 Games API: Delete assets
- [ ] #5 Arcade API: Delete emulator package, tool package or firmware file from user's cloud storage
<!-- AC:END -->
