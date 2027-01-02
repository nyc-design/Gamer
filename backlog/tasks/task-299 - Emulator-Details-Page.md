---
id: TASK-299
title: Emulator Details Page
status: To Do
assignee: []
created_date: '2027-01-02T00:01:34Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-238
  - TASK-248
  - TASK-239
  - TASK-240
  - TASK-243
  - TASK-249
  - TASK-250
  - TASK-255
references:
  - .excalidraw/mobile/emulator-details-page.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 299000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Emulator Details Page of the web app is not built yet. Each acceptance criterion is one capability line of the page in the Client API's capability note, and the wireframe shows where each one sits. The page calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Show emulator details and releases through arcade api
- [ ] #2 Show the platforms the emulator runs, with the core and whether the emulator is the default for each, through arcade api
- [ ] #3 List the actions the emulator offers during play, such as save state, with the platforms each is limited to, through arcade api
- [ ] #4 Mark which actions Gamer ships and which the user added through arcade api
- [ ] #5 Mark which shipped actions are common actions, which a hotkey profile binds once for every emulator, through arcade api
- [ ] #6 Delete an action the user added to an emulator through arcade api
- [ ] #7 Set the default release of the emulator through arcade api
- [ ] #8 Make the emulator the default for a platform through arcade api
- [ ] #9 List required and added firmware files through arcade api
- [ ] #10 List emulator configurations through arcade api
- [ ] #11 Delete emulator release through arcade api
- [ ] #12 Add firmware file through arcade api
- [ ] #13 Delete firmware file through arcade api
- [ ] #14 delete emulator configuration through arcade api
<!-- AC:END -->
