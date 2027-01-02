---
id: TASK-300
title: Emulator Release Modal
status: To Do
assignee: []
created_date: '2027-01-02T00:01:35Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-242
  - TASK-241
  - TASK-244
  - TASK-245
references:
  - .excalidraw/mobile/emulator-release-modal.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 300000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Emulator Release Modal of the web app is not built yet. Each acceptance criterion is one capability line of the modal in the Client API's capability note, and the wireframe shows where each one sits. The modal calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Show a release with its packages for each operating system and CPU through arcade api
- [ ] #2 Show the launch command Gamer runs for a release, read-only, through arcade api
- [ ] #3 Add a release, which takes its launch command and action triggers from Gamer's definition, through arcade api
- [ ] #4 Add a package for one operating system and CPU, with its executable path and whether it is unpacked, through arcade api
- [ ] #5 Remove a package from a release through arcade api
<!-- AC:END -->
