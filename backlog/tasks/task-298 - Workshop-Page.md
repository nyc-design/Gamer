---
id: TASK-298
title: Workshop Page
status: To Do
assignee: []
created_date: '2027-01-02T00:01:33Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-237
  - TASK-256
  - TASK-257
references:
  - .excalidraw/mobile/workshop-page.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 298000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Workshop Page of the web app is not built yet. Each acceptance criterion is one capability line of the page in the Client API's capability note, and the wireframe shows where each one sits. The page calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 List the emulators Gamer ships a definition for, with whether each has a release, through arcade api
- [ ] #2 List the runners that start PC games, such as Proton and Steam, which are emulators of the kind runner, through arcade api
- [ ] #3 List available tools through arcade api
- [ ] #4 Mark which tools Gamer ships and which the user created through arcade api
- [ ] #5 Create new tool through arcade api
<!-- AC:END -->
