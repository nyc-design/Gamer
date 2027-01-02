---
id: TASK-295
title: Session Management Page
status: To Do
assignee: []
created_date: '2027-01-02T00:01:31Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-231
  - TASK-235
  - TASK-236
references:
  - .excalidraw/mobile/session-management-page.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 295000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Session Management Page of the web app is not built yet. Each acceptance criterion is one capability line of the page in the Client API's capability note, and the wireframe shows where each one sits. The page calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 show session status through Arcade API
- [ ] #2 Show the games of the session, with the launch game marked, through Arcade API
- [ ] #3 Show the save slot of each game in the session and its latest version through Arcade API + Saves API
- [ ] #4 Show the emulator, its release and the tools of the session, with the option values of each tool, through Arcade API
- [ ] #5 Show the emulator configuration, controller mapping, hotkey profile and shader of the session through Arcade API
- [ ] #6 Show status of configuration change through Arcade API
- [ ] #7 Show status of additions to session through Arcade API
- [ ] #8 List the actions the session's emulator and tools offer, with the parameters of each, through Arcade API
- [ ] #9 Show status of actions through Arcade API
- [ ] #10 List the bindings of the session's hotkey profile that work in this session through Arcade API
- [ ] #11 Show the error and the end of the log when a command such as launch fails through Arcade API
- [ ] #12 show Punktfunk connection details through Arcade API
- [ ] #13 show save slot result, which is the new version and its branch, through Arcade API
- [ ] #14 Initiate action through Arcade API
- [ ] #15 end session through Arcade API
<!-- AC:END -->
