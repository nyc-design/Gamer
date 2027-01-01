---
id: TASK-78
title: 'create_session: POST /sessions'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:38Z'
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
ordinal: 78000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_session` in the Sessions Route of the Arcade API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Start session
- [ ] #2 Client API: Start a session with one launch game and any number of other games, each with the save slot chosen for it or none
- [ ] #3 Client API: Take the release chosen for each game of the session, and use the preferred or most recently added release of a game when the request names none
- [ ] #4 Client API: Pick the runner of a PC launch game from the game sources each runner handles, without a choice by the user
- [ ] #5 Client API: Refuse to start a session when the user does not have one of its games or the games are not all on one platform, by getting each game
- [ ] #6 Client API: Give the arcade only the bindings of the hotkey profile whose action the session's emulator or tools offer, each with the trigger of that action
- [ ] #7 Client API: Take the option values of each selected tool when a session starts
- [ ] #8 Client API: Launch a PC game with the executable path stored on its release, and fail the launch with an error when the release has none or the file is not there after installation
<!-- AC:END -->
