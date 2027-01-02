---
id: TASK-139
title: 'create_shader_preset: POST /shaders/presets'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:03Z'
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
ordinal: 139000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_shader_preset` in the Shaders Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Create a shader preset from the shipped shader named in the request, with the parameter values the user changed
- [ ] #2 Client API: Reject a shader preset with a parameter the shader does not have or a value outside the parameter's range
<!-- AC:END -->
