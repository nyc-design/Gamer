---
id: TASK-189
title: 'create_game_save_slot: POST /games/save-slots'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:29Z'
labels:
  - client_api
  - route:game_details_page
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-50
references:
  - services/backend/client_api/app/api/game_details_page_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 189000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_game_save_slot` in the Game Details Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Save Slot Creation Modal: Create an empty save slot
- [ ] #2 Save Slot Creation Modal: Create a save slot from uploaded save version, which becomes the first version of the branch the slot is pinned to
<!-- AC:END -->
