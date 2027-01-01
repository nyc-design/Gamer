---
id: TASK-82
title: 'update_session: PATCH /sessions/{session_id}'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:39Z'
labels:
  - arcade_api
  - route:sessions
  - endpoint
milestone: m-0
dependencies:
  - TASK-69
  - TASK-70
references:
  - services/backend/arcade_api/app/api/sessions_route.py
  - ./.vnoc/nodes/N4/23T3MW9QZWR8Z6FWTW8CJT1GN4/arcade-api-capabilities.md
ordinal: 82000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`update_session` in the Sessions Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Switch the controller mapping, hotkey profile or shader of a running session, through optional fields of the same request that adds games, save slots and tools
- [ ] #2 Client API: Add a game, a save slot for a game that has none, or a tool to a running session, through add-only fields, so nothing is removed from a session
- [ ] #3 Client API: Take the release chosen for an added game, and use the preferred or most recently added release when the request names none
- [ ] #4 Client API: Return the commands a change queued, so that the status of each can be shown
<!-- AC:END -->
