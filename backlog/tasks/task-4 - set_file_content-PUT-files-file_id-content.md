---
id: TASK-4
title: 'set_file_content: PUT /files/{file_id}/content'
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
ordinal: 4000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`set_file_content` in the Files Route of the Storage API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Saves API: Upload the content of a save file to a user's cloud storage
- [ ] #2 Saves API: Upload the content of a capture file to a user's cloud storage
- [ ] #3 Games API: Upload the content of a file to cloud storage
- [ ] #4 Games API: Upload the content of a game/platform/manufacturer asset
- [ ] #5 Arcade API: Upload the content of a new emulator package, tool package or firmware file to user's cloud storage
<!-- AC:END -->
