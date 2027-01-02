---
id: TASK-203
title: 'get_hotkey_profile: GET /hotkey-profiles/{profile_id}'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:36Z'
labels:
  - client_api
  - route:configurations_page
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-134
references:
  - services/backend/client_api/app/api/configurations_page_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 203000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`get_hotkey_profile` in the Configurations Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Hotkey Profile Modal: Show a hotkey profile with its bindings in three groups: Gamer actions, common emulator actions, and actions of one emulator or tool
- [ ] #2 Hotkey Profile Modal: Show how many emulators support each bound common action
<!-- AC:END -->
