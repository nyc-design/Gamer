---
id: TASK-302
title: Tool Details Page
status: To Do
assignee: []
created_date: '2027-01-02T00:01:36Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-258
  - TASK-264
  - TASK-259
  - TASK-272
  - TASK-269
  - TASK-260
references:
  - .excalidraw/mobile/tool-details-page.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 302000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Tool Details Page of the web app is not built yet. Each acceptance criterion is one capability line of the page in the Client API's capability note, and the wireframe shows where each one sits. The page calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Show tool details and releases through arcade api
- [ ] #2 Show a tool Gamer ships as read-only, because only a tool the user created can be changed, through arcade api
- [ ] #3 Delete tool release through arcade api
- [ ] #4 Modify tool settings through arcade api
- [ ] #5 Set when the tool runs: before launch, around the emulator, alongside it, or loaded by the emulator, through arcade api
- [ ] #6 Set the operating systems, platforms, emulators and runners the tool works with through arcade api
- [ ] #7 List the options of the tool, which are the values the user chooses for the tool in the Session Builder, through arcade api
- [ ] #8 Warn about an option that no release's launch command uses through arcade api
- [ ] #9 Delete an option of a tool the user created through arcade api
- [ ] #10 List the actions of the tool, each as a key press or a command, through arcade api
- [ ] #11 Delete an action of a tool the user created through arcade api
- [ ] #12 Set the default release of the tool through arcade api
- [ ] #13 Delete tool through arcade api
<!-- AC:END -->
