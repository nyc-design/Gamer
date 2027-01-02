---
id: TASK-294
title: Session Builder Page
status: To Do
assignee: []
created_date: '2027-01-02T00:01:31Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-227
  - TASK-228
  - TASK-229
  - TASK-230
references:
  - .excalidraw/mobile/session-builder-page.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 294000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Session Builder Page of the web app is not built yet. Each acceptance criterion is one capability line of the page in the Client API's capability note, and the wireframe shows where each one sits. The page calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Show list of available arcades through arcade api
- [ ] #2 Search the library as the user types, to add a game to the session, through games api
- [ ] #3 List the releases of each added game that are ready, to choose one per game, with the preferred release chosen first, or the most recently added release when the game has no preferred one, through games api
- [ ] #4 List the save slots of each added game, to choose one or none per game, through saves api
- [ ] #5 emulators, arcades, tools, and configurations through arcade api
- [ ] #6 List the shipped shaders and the user's shader presets, to choose one or no shader, through arcade api
- [ ] #7 Show missing firmware for the selected emulator through arcade api
- [ ] #8 Show the options of each selected tool, with their defaults, through arcade api
- [ ] #9 Show how many bindings of the chosen hotkey profile work with the chosen emulator and tools through arcade api
- [ ] #10 Warn about each setting of the chosen emulator configuration that the chosen emulator release does not have, through arcade api
- [ ] #11 session start through arcade api
- [ ] #12 Mark one added game as the launch game, which is the game the emulator starts, through arcade api
- [ ] #13 Start each game with the release chosen for it through arcade api
- [ ] #14 Require a save slot, existing or new, for the launch game only through arcade api
<!-- AC:END -->
