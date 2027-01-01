---
id: TASK-72
title: 'create_arcade_enrollment_code: POST /arcades/enrollment-codes'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:36Z'
labels:
  - arcade_api
  - route:arcades
  - endpoint
milestone: m-0
dependencies:
  - TASK-69
  - TASK-70
references:
  - services/backend/arcade_api/app/api/arcades_route.py
  - ./.vnoc/nodes/N4/23T3MW9QZWR8Z6FWTW8CJT1GN4/arcade-api-capabilities.md
ordinal: 72000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_arcade_enrollment_code` in the Arcades Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Create a one-time enrollment code for a signed-in user, which the user gives to the Arcade Agent on a new machine
<!-- AC:END -->
