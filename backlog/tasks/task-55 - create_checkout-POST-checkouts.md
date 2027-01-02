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
- [ ] #1 Arcade API: Check out the save slot named in the request for an emulator, which is refused while another lease on the slot is active. The request names the emulator, its core and options, the profile where the emulator keeps saves per profile, and the ROM facts of the release, which the caller got from the Games API (the lease and when it expires, the base version, the paths the emulator saves to, and the download link of the save archive, which is left out for an empty slot)
- [ ] #2 Arcade API: Get the current version as one archive converted for the emulator, in which every path is relative to the emulator's save root, as in RomM. The archive of a PC game names a place with the first folder of each path, which is game for the install folder and prefix for the Proton prefix
<!-- AC:END -->
