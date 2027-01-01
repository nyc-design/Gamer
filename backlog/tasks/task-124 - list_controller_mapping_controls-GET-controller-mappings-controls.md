---
id: TASK-124
title: 'list_controller_mapping_controls: GET /controller-mappings/controls'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:55Z'
labels:
  - arcade_api
  - route:controller_mappings
  - endpoint
milestone: m-0
dependencies:
  - TASK-69
  - TASK-70
references:
  - services/backend/arcade_api/app/api/controller_mappings_route.py
  - ./.vnoc/nodes/N4/23T3MW9QZWR8Z6FWTW8CJT1GN4/arcade-api-capabilities.md
ordinal: 124000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`list_controller_mapping_controls` in the Controller Mappings Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: List available controls for controller mappings, for the emulator and platform given in the query
<!-- AC:END -->
