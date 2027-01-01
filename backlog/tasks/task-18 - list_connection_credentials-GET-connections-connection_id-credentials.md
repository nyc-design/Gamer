---
id: TASK-18
title: 'list_connection_credentials: GET /connections/{connection_id}/credentials'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:18Z'
labels:
  - credentials_api
  - route:credentials
  - endpoint
milestone: m-0
dependencies:
  - TASK-10
  - TASK-11
references:
  - services/backend/credentials_api/app/api/credentials_route.py
  - ./.vnoc/nodes/W2/1Y09JT6Y2E8WEKDWATMR4BDYW2/credentials-api-capabilities.md
ordinal: 18000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`list_connection_credentials` in the Credentials Route of the Credentials API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Storage API: Get a user's credentials for a cloud storage provider
- [ ] #2 Storage API: Get a user's credentials for a debrid service
- [ ] #3 Arcade API: Get a user's Steam login to install or launch a Steam game
<!-- AC:END -->
