---
id: TASK-168
title: 'set_source_entry_match: PUT /source-entries/{entry_id}/match'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:18Z'
labels:
  - client_api
  - route:source_entry_search_modal
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-27
references:
  - services/backend/client_api/app/api/source_entry_search_modal_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 168000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`set_source_entry_match` in the Source Entry Search Modal Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Source Entry Search Modal: Correct the game or content type matched to a source entry
- [ ] #2 Source Entry Search Modal: Confirm that a match that needs review is right, without opening the correction sheet
- [ ] #3 Source Entry Search Modal: Match an entry to the game the modal was opened from in one tap
<!-- AC:END -->
