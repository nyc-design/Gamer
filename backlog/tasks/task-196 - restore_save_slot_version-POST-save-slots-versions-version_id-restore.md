---
id: TASK-196
title: 'restore_save_slot_version: POST /save-slots/versions/{version_id}/restore'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:33Z'
labels:
  - client_api
  - route:save_slot_modal
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-58
  - TASK-52
references:
  - services/backend/client_api/app/api/save_slot_modal_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 196000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`restore_save_slot_version` in the Save Slot Modal Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Save Slot Modal: Restore an older version, which makes a copy of it as the first version of a new branch and pins the slot to that branch, so the branch it came from keeps every version
<!-- AC:END -->
