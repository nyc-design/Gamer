---
id: TASK-287
title: Save Slot Creation Modal
status: To Do
assignee: []
created_date: '2027-01-02T00:01:26Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-189
references:
  - .excalidraw/mobile/save-slot-creation-modal.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 287000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Save Slot Creation Modal of the web app is not built yet. Each acceptance criterion is one capability line of the modal in the Client API's capability note, and the wireframe shows where each one sits. The modal calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Create an empty save slot through saves api
- [ ] #2 Create a save slot from uploaded save version, which becomes the first version of the branch the slot is pinned to, through saves api
<!-- AC:END -->
