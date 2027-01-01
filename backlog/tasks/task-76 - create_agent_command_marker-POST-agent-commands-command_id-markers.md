---
id: TASK-76
title: 'create_agent_command_marker: POST /agent/commands/{command_id}/markers'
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
ordinal: 76000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_agent_command_marker` in the Agent Route of the Arcade API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Arcade Agent: Report commands progress and results
- [ ] #2 Arcade Agent: Report tailnet address
<!-- AC:END -->
