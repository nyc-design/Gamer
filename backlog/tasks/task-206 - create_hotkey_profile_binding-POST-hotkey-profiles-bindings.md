---
id: TASK-206
title: 'create_hotkey_profile_binding: POST /hotkey-profiles/bindings'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:38Z'
labels:
  - client_api
  - route:configurations_page
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-131
references:
  - services/backend/client_api/app/api/configurations_page_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 206000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_hotkey_profile_binding` in the Configurations Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Hotkey Binding Modal: Bind a combination of controller buttons, or of a key with modifiers, to an action
- [ ] #2 Hotkey Binding Modal: Reject a combination that another binding of the profile uses, and name that binding
<!-- AC:END -->
