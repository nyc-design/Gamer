---
id: TASK-54
title: 'create_slot_save: POST /slots/{slot_id}/saves'
status: To Do
assignee: []
created_date: '2027-01-01T23:59:30Z'
updated_date: '2027-01-02T06:47:23Z'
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
ordinal: 54000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`create_slot_save` in the Saves Route of the Saves API is a stub that answers 501. It is called by another Gamer API. This task follows the endpoint from stub to outline, implementation and review. The stage marker above the function in the route file is the truth about its stage, and this task's milestone follows the marker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Client API: Upload a save to a slot, with no lease, as one raw file or one archive with paths relative to the save root. The Saves API adds it as the next version of the branch the slot is pinned to, and the slot stays pinned to that branch. The request names the client the save came from, and the emulator and the ROM facts when the save is in an emulator's layout
- [ ] #2 Client API: Reject an upload with no lease while the slot is checked out
- [ ] #3 Arcade API: Save the session's files under its lease as one archive with paths relative to the save root, or as one raw file when the save is a single file, without naming a parent version. The request names the emulator and the ROM facts again, because the lease does not store them, and the client the save came from. The first save of a lease follows the version that was checked out, and each later save follows the lease's previous save. The lease stays active and each save renews it, so a session can save many times, and the answer has the new version with its branch, which the session shows as its save result
- [ ] #4 Arcade API: Make no new version when the files are identical to the lease's previous save, so a repeated call is harmless. A change of the in-game clock alone is a change, so it makes a new version
- [ ] #5 Arcade API: Store the save of a state slot as the emulator's own file, without converting it. For a save slot, set the emulator the slot requires when a save arrives that cannot be converted for another emulator
- [ ] #6 Arcade API: Record the console clock that the client reports for the moment of the save, and add the seconds played since the previous save, which the client also reports, to the play time of the version's history. The first save that reports a console clock clears the clock the user set for the next session
- [ ] #7 Arcade API: Accept a save under a lease that has expired. When another lease holds the slot by then, or the slot's current version is no longer the save's parent, the save starts a side branch and the slot stays pinned where it is
- [ ] #8 Arcade API: Pin an empty slot to the branch its first save starts. An empty slot has no versions, so that save has no parent and starts a branch
- [ ] #9 Arcade API: Give each new version its branch identifier once, when it is created: the branch of its parent when it is the parent's first child, and its own identifier when it is a later child or has no parent
<!-- AC:END -->
