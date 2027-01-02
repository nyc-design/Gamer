---
id: TASK-290
title: Hotkey Profile Modal
status: To Do
assignee: []
created_date: '2027-01-02T00:01:28Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-203
  - TASK-204
  - TASK-205
  - TASK-208
references:
  - .excalidraw/mobile/hotkey-profile-modal.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 290000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Hotkey Profile Modal of the web app is not built yet. Each acceptance criterion is one capability line of the modal in the Client API's capability note, and the wireframe shows where each one sits. The modal calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Show a hotkey profile with its bindings in three groups: Gamer actions, common emulator actions, and actions of one emulator or tool, through arcade api
- [ ] #2 Show how many emulators support each bound common action through arcade api
- [ ] #3 Rename a hotkey profile through arcade api
- [ ] #4 Delete a hotkey profile through arcade api
- [ ] #5 Remove a binding from a hotkey profile through arcade api
<!-- AC:END -->
