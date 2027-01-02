---
id: TASK-308
title: 'Arcade API: console clock, play time and converted download for save slots'
status: To Do
assignee: []
created_date: '2027-01-02T17:34:06Z'
updated_date: '2027-01-02T18:13:18Z'
labels:
  - arcade_api
dependencies: []
references:
  - .vnoc/nodes/PV/6PY4YWDX5P9AS2HDZCEQTXYEPV/saves-api-capabilities.md
  - docs/api-conventions.md
  - https://github.com/nyc-design/Gamer/pull/43
ordinal: 308000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Requested by the Saves API's agent on 2027-01-02, after the user's decisions. A save slot can ask for a console clock, which is the date and time the emulated console shows, so a user can play a game in the year it came out. Rules 22, 23, 25 and 26 of docs/api-conventions.md (pull request 43) define what the Saves API expects from a caller. The lease no longer remembers the emulator or the ROM facts, and the checkout no longer answers with a link to a converted archive.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 create_session tells POST /checkouts whether the arcade can set the emulator's clock, and refuses to start when the Saves API refuses the checkout for that reason
- [ ] #2 The launch starts the emulator at the console clock the checkout returns, with libfaketime or the emulator's own clock setting, and leaves the clock alone when the checkout returns none
- [ ] #3 The session downloads each checked out version from GET /versions/{version_id}/export, with the emulator and the ROM facts in the request
- [ ] #4 Each save to POST /slots/{slot_id}/saves names the emulator, the ROM facts and the client name, and reports the console clock at the moment of the save and the seconds played since the previous save
- [ ] #5 docs/arcade-architecture.md says how the Arcade Agent sets the clock for each supported emulator
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2027-01-02: A save state is a save slot of kind state (rules 27 and 28 of docs/api-conventions.md, pull request 44). The Saves API refuses a checkout that names another emulator than the slot requires, and stores a state as the emulator's own file.
<!-- SECTION:NOTES:END -->
