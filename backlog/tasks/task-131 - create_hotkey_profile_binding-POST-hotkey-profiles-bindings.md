---
id: TASK-131
title: 'create_hotkey_profile_binding: POST /hotkey-profiles/bindings'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:58Z'
labels:
  - arcade_api
  - route:hotkey_profiles
  - endpoint
milestone: m-0
dependencies:
  - TASK-69
  - TASK-70
references:
  - services/backend/arcade_api/app/api/hotkey_profiles_route.py
  - ./.vnoc/nodes/N4/23T3MW9QZWR8Z6FWTW8CJT1GN4/arcade-api-capabilities.md
ordinal: 131000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_hotkey_profile_binding` in the Hotkey Profiles Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Add a binding to a hotkey profile, in one of three groups: Gamer actions, common emulator actions, and actions of one emulator or tool
- [ ] #2 Client API: Reject a new binding whose combination another binding of the hotkey profile has, and name the binding that has it
<!-- AC:END -->
