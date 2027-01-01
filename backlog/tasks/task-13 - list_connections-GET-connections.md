---
id: TASK-13
title: 'list_connections: GET /connections'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:17Z'
labels:
  - credentials_api
  - route:connections
  - endpoint
milestone: m-0
dependencies:
  - TASK-10
  - TASK-11
references:
  - services/backend/credentials_api/app/api/connections_route.py
  - ./.vnoc/nodes/W2/1Y09JT6Y2E8WEKDWATMR4BDYW2/credentials-api-capabilities.md
ordinal: 13000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`list_connections` in the Connections Route of the Credentials API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Storage API: List a user's connected storage providers and debrid services
- [ ] #2 Arcade API: Check whether a user has a Steam login
<!-- AC:END -->
