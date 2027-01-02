---
id: TASK-291
title: Hotkey Binding Modal
status: To Do
assignee: []
created_date: '2027-01-02T00:01:29Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-201
  - TASK-206
  - TASK-207
references:
  - .excalidraw/mobile/hotkey-binding-modal.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 291000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Hotkey Binding Modal of the web app is not built yet. Each acceptance criterion is one capability line of the modal in the Client API's capability note, and the wireframe shows where each one sits. The modal calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 List the actions a binding can use: Gamer's, the common emulator actions, and the specific actions of each emulator and tool, through arcade api
- [ ] #2 Show which emulators support a common emulator action through arcade api
- [ ] #3 Bind a combination of controller buttons, or of a key with modifiers, to an action through arcade api
- [ ] #4 Reject a combination that another binding of the profile uses, and name that binding, through arcade api
- [ ] #5 Change the combination or the action of a binding through arcade api
<!-- AC:END -->
