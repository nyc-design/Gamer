---
id: TASK-195
title: 'set_save_slot_version_keep: PUT /save-slots/versions/{version_id}/keep'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:32Z'
labels:
  - client_api
  - route:save_slot_modal
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-62
references:
  - services/backend/client_api/app/api/save_slot_modal_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 195000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`set_save_slot_version_keep` in the Save Slot Modal Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Save Slot Modal: Keep a save version, so automatic pruning skips it, or stop keeping it
<!-- AC:END -->
