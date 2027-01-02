---
id: TASK-166
title: 'list_source_entries: GET /source-entries'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:17Z'
labels:
  - client_api
  - route:source_entry_search_modal
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-26
references:
  - services/backend/client_api/app/api/source_entry_search_modal_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 166000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`list_source_entries` in the Source Entry Search Modal Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Source Entry Search Modal: Search the entries of all game sources and catalogs
- [ ] #2 Source Entry Search Modal: Search the entries of one game source, when the modal is opened from that source
- [ ] #3 Source Entry Search Modal: Filter entries by match status, such as needs review or unresolved
<!-- AC:END -->
