---
id: TASK-174
title: >-
  set_game_release_executable_path: PUT
  /games/releases/{release_id}/executable-path
status: To Do
assignee: []
created_date: '2027-01-02T00:00:21Z'
labels:
  - client_api
  - route:game_details_page
  - endpoint
milestone: m-0
dependencies:
  - TASK-151
  - TASK-152
  - TASK-38
references:
  - services/backend/client_api/app/api/game_details_page_route.py
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 174000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`set_game_release_executable_path` in the Game Details Page Route of the Client API is a stub that answers 501. It is called by a caller outside the backend. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Game Details Page: Choose the file of a PC release that Play starts, from the files of the release, when Gamer found none or found the wrong one
<!-- AC:END -->
