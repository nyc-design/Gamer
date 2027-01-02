---
id: TASK-288
title: Configurations Page
status: To Do
assignee: []
created_date: '2027-01-02T00:01:27Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-200
  - TASK-202
  - TASK-209
  - TASK-210
  - TASK-214
  - TASK-216
  - TASK-222
references:
  - .excalidraw/mobile/configurations-page.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 288000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Configurations Page of the web app is not built yet. Each acceptance criterion is one capability line of the page in the Client API's capability note, and the wireframe shows where each one sits. The page calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 List hotkey profiles, each with its device, its number of bindings and whether it is the default, through arcade api
- [ ] #2 Create a hotkey profile for a controller or a keyboard, which starts with Gamer's default bindings, through arcade api
- [ ] #3 Make a hotkey profile the default for new sessions
- [ ] #4 List the shaders Gamer ships, each with a short description, through arcade api
- [ ] #5 List the user's shader presets, each with the shader it is based on, through arcade api
- [ ] #6 Delete a shader preset through arcade api
- [ ] #7 List the controller mappings of every emulator, each with its emulator and platform, through arcade api
- [ ] #8 Delete a controller mapping through arcade api
<!-- AC:END -->
