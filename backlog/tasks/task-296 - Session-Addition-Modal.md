---
id: TASK-296
title: Session Addition Modal
status: To Do
assignee: []
created_date: '2027-01-02T00:01:32Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-233
  - TASK-232
  - TASK-234
references:
  - .excalidraw/mobile/session-addition-modal.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 296000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Session Addition Modal of the web app is not built yet. Each acceptance criterion is one capability line of the modal in the Client API's capability note, and the wireframe shows where each one sits. The modal calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Search the library as the user types, for a game to add to the running session, through games api
- [ ] #2 List the releases of the chosen game that are ready, to choose one, with the preferred release chosen first, or the most recently added release when the game has no preferred one, through games api
- [ ] #3 List the save slots of a game of the session, to choose one, a new one or none, through saves api
- [ ] #4 List the tools that work with the session's emulator, with the options of each, through arcade api
- [ ] #5 Add a game to the running session, with the release chosen for it and a save slot or none, through Arcade API
- [ ] #6 Give a save slot to a game of the session that has none through Arcade API
- [ ] #7 Add a tool to the running session, with its option values, through Arcade API
<!-- AC:END -->
