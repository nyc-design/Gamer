---
id: TASK-61
title: 'resolve_version_file: GET /versions/files/{file_id}/resolve'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:32Z'
updated_date: '2027-01-02T06:47:26Z'
labels:
  - saves_api
  - route:saves
  - endpoint
milestone: m-0
dependencies:
  - TASK-47
  - TASK-48
references:
  - services/backend/saves_api/app/api/saves_route.py
  - ./.vnoc/nodes/PV/6PY4YWDX5P9AS2HDZCEQTXYEPV/saves-api-capabilities.md
ordinal: 61000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`resolve_version_file` in the Saves Route of the Saves API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Arcade API: Resolve the download link of one save file of a checked out version, at the moment the session WebDAV reads the file
<!-- AC:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Removed on 2027-01-02 by the user's decision. A checkout now answers with a link to one archive of the save, so no endpoint resolves one file of a save. The stub, its contract class, test row, LikeC4 element and capability line are removed in pull request 40.
<!-- SECTION:FINAL_SUMMARY:END -->
