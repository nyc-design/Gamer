---
id: TASK-276
title: 'get_settings_provider_login: GET /settings/providers/{provider_id}/login'
status: To Do
assignee: []
created_date: '2027-01-02T00:01:19Z'
labels:
  - client_api
  - route:settings_page
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-15
references:
  - services/backend/client_api/app/api/settings_page_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 276000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`get_settings_provider_login` in the Settings Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Settings Page: Show login status while a provider waits for approval
<!-- AC:END -->
