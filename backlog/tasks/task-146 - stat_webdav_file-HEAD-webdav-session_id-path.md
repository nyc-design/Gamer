---
id: TASK-146
title: 'stat_webdav_file: HEAD /webdav/{session_id}/{path}'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:07Z'
labels:
  - arcade_api
  - route:webdav
  - endpoint
milestone: m-0
dependencies:
  - TASK-69
  - TASK-70
references:
  - services/backend/arcade_api/app/api/webdav_route.py
  - ./.vnoc/nodes/N4/23T3MW9QZWR8Z6FWTW8CJT1GN4/arcade-api-capabilities.md
ordinal: 146000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`stat_webdav_file` in the WebDAV Route of the Arcade API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 rclone through WebDAV: WebDAV read the size and modification time of a file without its content
<!-- AC:END -->
