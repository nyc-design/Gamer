---
id: TASK-55
title: 'create_checkout: POST /checkouts'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:30Z'
updated_date: '2027-01-02T06:47:24Z'
labels:
  - saves_api
  - route:saves
  - endpoint
milestone: m-0
dependencies:
  - TASK-47
  - TASK-48
references:
  - services/backend/saves_api/app/api/saves_route.py
  - ./.vnoc/nodes/PV/6PY4YWDX5P9AS2HDZCEQTXYEPV/saves-api-capabilities.md
ordinal: 55000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_checkout` in the Saves Route of the Saves API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Arcade API: Check out the save slot named in the request for an emulator, which is refused while another lease on the slot is active. The request names the emulator, its core and options, the profile where the emulator keeps saves per profile, the ROM facts of the release, which the caller got from the Games API, and whether the client can set the emulator's clock (the lease and when it expires, the version that was checked out, the paths the emulator saves to, and the console clock to start the emulator at, which is left out when the slot uses the real clock)
- [ ] #2 Arcade API: Work out the console clock a session starts at. It is the clock the user set for the next session when there is one. Otherwise it is the clock of the checked out version plus the slot's gap (paused), or plus the real time since that version was saved (running)
- [ ] #3 Arcade API: Refuse to check out a slot that requires another emulator than the one the request names, which is so for every save state slot and for a save that cannot be converted
- [ ] #4 Arcade API: Refuse to check out a slot whose clock mode is paused or running for a client that cannot set the emulator's clock, because the game would see the real date
<!-- AC:END -->
