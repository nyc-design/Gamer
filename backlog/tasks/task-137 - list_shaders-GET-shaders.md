---
id: TASK-137
title: 'list_shaders: GET /shaders'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:01Z'
labels:
  - arcade_api
  - route:shaders
  - endpoint
milestone: m-0
dependencies:
  - TASK-69
  - TASK-70
references:
  - services/backend/arcade_api/app/api/shaders_route.py
  - ./.vnoc/nodes/N4/23T3MW9QZWR8Z6FWTW8CJT1GN4/arcade-api-capabilities.md
ordinal: 137000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`list_shaders` in the Shaders Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: List the shaders Gamer ships, which are tested on the Gamer image, each with a short description
<!-- AC:END -->
