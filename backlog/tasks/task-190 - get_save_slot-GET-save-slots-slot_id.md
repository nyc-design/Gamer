---
id: TASK-190
title: 'get_save_slot: GET /save-slots/{slot_id}'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:30Z'
labels:
  - client_api
  - route:save_slot_modal
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-51
  - TASK-60
references:
  - services/backend/client_api/app/api/save_slot_modal_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 190000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`get_save_slot` in the Save Slot Modal Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Save Slot Modal: Show save slot details, with the branch the slot is pinned to, the latest version of that branch, and whether the slot is checked out, which turns off uploading, pinning, going back, ending a branch and deleting
- [ ] #2 Save Slot Modal: List the other branches of the slot, each with the version it split off after and its latest version
- [ ] #3 Save Slot Modal: List the save versions of a branch when the user expands them
<!-- AC:END -->
