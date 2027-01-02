---
id: TASK-301
title: Emulator Configuration Modal
status: To Do
assignee: []
created_date: '2027-01-02T00:01:35Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-253
  - TASK-251
  - TASK-252
  - TASK-254
references:
  - .excalidraw/mobile/emulator-configuration-modal.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 301000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Emulator Configuration Modal of the web app is not built yet. Each acceptance criterion is one capability line of the modal in the Client API's capability note, and the wireframe shows where each one sits. The modal calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Show emulator configuration details through arcade api
- [ ] #2 List the fixed set of settings the emulator's definition offers, with the allowed values and default of each, through arcade api
- [ ] #3 Create emulator configuration through arcade api
- [ ] #4 Modify emulator configuration through arcade api
<!-- AC:END -->
