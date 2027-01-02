---
id: TASK-293
title: Play Page
status: To Do
assignee: []
created_date: '2027-01-02T00:01:30Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-223
  - TASK-224
  - TASK-225
  - TASK-226
references:
  - .excalidraw/mobile/play-page.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 293000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Play Page of the web app is not built yet. Each acceptance criterion is one capability line of the page in the Client API's capability note, and the wireframe shows where each one sits. The page calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 List the active sessions, each with its game, arcade and status, through Arcade API
- [ ] #2 List past sessions when the user expands them through Arcade API
- [ ] #3 Show list of arcades with online status through Arcade API
- [ ] #4 Show the active sessions of each arcade when the user expands it through Arcade API
- [ ] #5 request arcade enrollment code from Arcade API
- [ ] #6 delete an arcade through the Arcade API
<!-- AC:END -->
