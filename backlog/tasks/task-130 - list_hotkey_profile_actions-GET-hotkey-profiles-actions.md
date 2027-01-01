---
id: TASK-130
title: 'list_hotkey_profile_actions: GET /hotkey-profiles/actions'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:57Z'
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
ordinal: 130000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`list_hotkey_profile_actions` in the Hotkey Profiles Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: List the actions a hotkey can be bound to: Gamer's actions, the common emulator actions with the emulators that support each, and the specific actions of each emulator and tool
<!-- AC:END -->
