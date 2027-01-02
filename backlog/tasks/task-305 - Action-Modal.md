---
id: TASK-305
title: Action Modal
status: To Do
assignee: []
created_date: '2027-01-02T00:01:38Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-246
  - TASK-247
  - TASK-267
  - TASK-268
references:
  - .excalidraw/mobile/action-modal.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 305000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Action Modal of the web app is not built yet. Each acceptance criterion is one capability line of the modal in the Client API's capability note, and the wireframe shows where each one sits. The modal calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Add an action to an emulator, next to the actions Gamer ships, as a key press with modifiers or a command, through arcade api
- [ ] #2 Reject an action whose name one of Gamer's actions uses, or whose key one of Gamer's action triggers uses, through arcade api
- [ ] #3 Modify an action the user added to an emulator through arcade api
- [ ] #4 Add an action to a tool the user created, as a key press with modifiers or a command with parameters, through arcade api
- [ ] #5 Choose the window a tool's key press goes to, the emulator's or the tool's own, through arcade api
- [ ] #6 Reject an action whose name the tool already uses through arcade api
- [ ] #7 Modify an action of a tool the user created through arcade api
<!-- AC:END -->
