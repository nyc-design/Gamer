---
id: TASK-19
title: 'create_connection_auth_key: POST /connections/{connection_id}/auth-keys'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:19Z'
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
ordinal: 19000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_connection_auth_key` in the Credentials Route of the Credentials API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Arcade API: Get a Tailscale key for an arcade joining the user's tailnet
<!-- AC:END -->
