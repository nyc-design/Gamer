---
id: TASK-303
title: Tool Release Modal
status: To Do
assignee: []
created_date: '2027-01-02T00:01:37Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-262
  - TASK-261
  - TASK-265
  - TASK-266
  - TASK-263
references:
  - .excalidraw/mobile/tool-release-modal.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 303000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Tool Release Modal of the web app is not built yet. Each acceptance criterion is one capability line of the modal in the Client API's capability note, and the wireframe shows where each one sits. The modal calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Show a release with its packages for each operating system and CPU through arcade api
- [ ] #2 Show the launch command of a release and the placeholders it can use through arcade api
- [ ] #3 List the tool's options as placeholders for the launch command through arcade api
- [ ] #4 Add a release, which for a shipped tool takes its launch command and file placements from Gamer's definition, through arcade api
- [ ] #5 Add a package for one operating system and CPU, with its executable path and whether it is unpacked, through arcade api
- [ ] #6 Remove a package from a release through arcade api
- [ ] #7 Set the launch arguments and environment variables of a release of a tool the user created, for every package or for one, through arcade api
- [ ] #8 Set the files a release of a tool the user created places inside the emulator's folders, for a tool the emulator loads, through arcade api
<!-- AC:END -->
