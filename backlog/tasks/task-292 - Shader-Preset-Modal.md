---
id: TASK-292
title: Shader Preset Modal
status: To Do
assignee: []
created_date: '2027-01-02T00:01:29Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-215
  - TASK-211
  - TASK-212
  - TASK-213
references:
  - .excalidraw/mobile/shader-preset-modal.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 292000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Shader Preset Modal of the web app is not built yet. Each acceptance criterion is one capability line of the modal in the Client API's capability note, and the wireframe shows where each one sits. The modal calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Show the parameters of a shipped shader, each with its range, step and default, through arcade api
- [ ] #2 Create a shader preset from a shipped shader, with a name and the parameter values the user changed, through arcade api
- [ ] #3 Show a shader preset with its parameter values through arcade api
- [ ] #4 Rename a shader preset or change its parameter values through arcade api
<!-- AC:END -->
