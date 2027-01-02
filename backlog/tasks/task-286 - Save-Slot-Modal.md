---
id: TASK-286
title: Save Slot Modal
status: To Do
assignee: []
created_date: '2027-01-02T00:01:25Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-190
  - TASK-191
  - TASK-199
  - TASK-192
  - TASK-196
  - TASK-193
  - TASK-195
  - TASK-197
  - TASK-198
  - TASK-194
references:
  - .excalidraw/mobile/save-slot-modal.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 286000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Save Slot Modal of the web app is not built yet. Each acceptance criterion is one capability line of the modal in the Client API's capability note, and the wireframe shows where each one sits. The modal calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Show save slot details, with the branch the slot is pinned to, the latest version of that branch, and whether the slot is checked out, which turns off uploading, pinning, going back, ending a branch and deleting, through saves api
- [ ] #2 List the other branches of the slot, each with the version it split off after and its latest version, through saves api
- [ ] #3 List the save versions of a branch when the user expands them through saves api
- [ ] #4 Rename a save slot through saves api
- [ ] #5 Delete a save slot through saves api
- [ ] #6 Pin the slot to another branch through saves api
- [ ] #7 Restore an older version, which makes a copy of it as the first version of a new branch and pins the slot to that branch, so the branch it came from keeps every version, through saves api
- [ ] #8 End a branch, which hides it, through saves api
- [ ] #9 Keep a save version, so automatic pruning skips it, or stop keeping it, through saves api
- [ ] #10 Download a save version in a chosen format through saves api
- [ ] #11 Create a save slot from the latest version of a branch through saves api
- [ ] #12 Upload a save to the slot, which becomes the next version of the branch the slot is pinned to, through saves api
<!-- AC:END -->
