---
id: TASK-229
title: 'get_session_builder_choices: GET /session-builder/choices'
status: To Do
assignee: []
created_date: '2027-01-02T00:00:51Z'
labels:
  - client_api
  - route:session_builder_page
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-34
  - TASK-49
  - TASK-71
  - TASK-85
  - TASK-87
  - TASK-102
  - TASK-86
  - TASK-105
  - TASK-107
  - TASK-122
  - TASK-128
  - TASK-134
  - TASK-137
  - TASK-138
references:
  - services/backend/client_api/app/api/session_builder_page_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 229000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`get_session_builder_choices` in the Session Builder Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Session Builder Page: List the releases of each added game that are ready, to choose one per game, with the preferred release chosen first, or the most recently added release when the game has no preferred one
- [ ] #2 Session Builder Page: List the save slots of each added game, to choose one or none per game
- [ ] #3 Session Builder Page: Emulators, arcades, tools, and configurations
- [ ] #4 Session Builder Page: List the shipped shaders and the user's shader presets, to choose one or no shader
- [ ] #5 Session Builder Page: Show missing firmware for the selected emulator
- [ ] #6 Session Builder Page: Show the options of each selected tool, with their defaults
- [ ] #7 Session Builder Page: Show how many bindings of the chosen hotkey profile work with the chosen emulator and tools
- [ ] #8 Session Builder Page: Warn about each setting of the chosen emulator configuration that the chosen emulator release does not have
<!-- AC:END -->
