---
id: TASK-309
title: 'Client API: let the user manage a save slot''s console clock and see play time'
status: To Do
assignee: []
created_date: '2027-01-02T17:34:07Z'
updated_date: '2027-01-02T18:13:18Z'
labels:
  - client_api
dependencies: []
references:
  - .vnoc/nodes/PV/6PY4YWDX5P9AS2HDZCEQTXYEPV/saves-api-capabilities.md
  - docs/api-conventions.md
  - https://github.com/nyc-design/Gamer/pull/43
ordinal: 309000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Requested by the Saves API's agent on 2027-01-02, after the user's decisions. A save slot has a clock mode (real, paused or running), a gap for the paused mode and a console clock the user can set for the next session. A save version has a console clock, a play time for its whole history and the name of the client it came from. Rules 25 and 26 of docs/api-conventions.md (pull request 43) define them. The Saves API offers them on GET /slots, GET /slots/{slot_id}, POST /slots, PATCH /slots/{slot_id} and GET /versions. The Client API's capability note, wireframes and endpoint call lists do not cover them yet.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The user can set a slot's clock mode and the gap of the paused mode, when creating a slot and afterwards
- [ ] #2 The user can set or remove the console clock the next session starts at
- [ ] #3 The slot list and the slot details show the play time and the console clock of the current version
- [ ] #4 The version list shows the console clock, the play time and the client of each version
- [ ] #5 An upload from the web app names the client, and the emulator and ROM facts when the save is in an emulator's layout
- [ ] #6 The Client API's capability note, the save slot wireframes and the LikeC4 model carry these capabilities
- [ ] #7 The user can create a save slot for save states of one emulator, and the slot list shows saves and save states apart, with the emulator a slot requires (rules 27 and 28, pull request 44)
<!-- AC:END -->
