---
id: TASK-218
title: 'list_controller_mapping_emulators: GET /controller-mappings/emulators'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:44Z'
labels:
  - client_api
  - route:configurations_page
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-85
references:
  - services/backend/client_api/app/api/configurations_page_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 218000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`list_controller_mapping_emulators` in the Configurations Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Controller Mapping Modal: List the emulators and their platforms a mapping can be made for
<!-- AC:END -->
