---
id: TASK-284
title: Source Entry Search Modal
status: To Do
assignee: []
created_date: '2027-01-02T00:01:24Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-166
  - TASK-167
  - TASK-168
references:
  - .excalidraw/mobile/source-entry-search-modal.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 284000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Source Entry Search Modal of the web app is not built yet. Each acceptance criterion is one capability line of the modal in the Client API's capability note, and the wireframe shows where each one sits. The modal calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Search the entries of all game sources and catalogs through Games API
- [ ] #2 Search the entries of one game source, when the modal is opened from that source, through Games API
- [ ] #3 Filter entries by match status, such as needs review or unresolved, through Games API
- [ ] #4 Show live game search results while the user types the game an entry belongs to, through Games API
- [ ] #5 Correct the game or content type matched to a source entry through Games API
- [ ] #6 Confirm that a match that needs review is right, without opening the correction sheet, through Games API
- [ ] #7 Match an entry to the game the modal was opened from in one tap, through Games API
<!-- AC:END -->
