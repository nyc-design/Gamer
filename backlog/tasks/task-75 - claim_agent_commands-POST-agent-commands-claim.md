---
id: TASK-75
title: 'claim_agent_commands: POST /agent/commands/claim'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:37Z'
labels:
  - arcade_api
  - route:agent
  - endpoint
milestone: m-0
dependencies:
  - TASK-69
  - TASK-70
references:
  - services/backend/arcade_api/app/api/agent_route.py
  - ./.vnoc/nodes/N4/23T3MW9QZWR8Z6FWTW8CJT1GN4/arcade-api-capabilities.md
ordinal: 75000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`claim_agent_commands` in the Agent Route of the Arcade API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Arcade Agent: Claim commands
- [ ] #2 Arcade Agent: Get the launch command with the release's arguments and environment filled in for the session
- [ ] #3 Arcade Agent: Get each selected tool's part of the start: a command before launch, arguments around the emulator, or a process alongside it
- [ ] #4 Arcade Agent: Get the config files to place, with the release's action triggers and controller bindings written in
- [ ] #5 Arcade Agent: Get an action to carry out: the release's trigger for a shipped emulator action, and otherwise the action's key press with its target window or its command
<!-- AC:END -->
