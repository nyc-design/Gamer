---
id: TASK-285
title: Game Details Page
status: To Do
assignee: []
created_date: '2027-01-02T00:01:24Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-169
  - TASK-172
  - TASK-170
  - TASK-185
  - TASK-171
  - TASK-173
  - TASK-174
  - TASK-175
  - TASK-176
  - TASK-177
  - TASK-178
  - TASK-179
  - TASK-180
  - TASK-181
  - TASK-182
  - TASK-183
  - TASK-184
  - TASK-186
  - TASK-187
  - TASK-188
references:
  - .excalidraw/mobile/game-details-page.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 285000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Game Details Page of the web app is not built yet. Each acceptance criterion is one capability line of the page in the Client API's capability note, and the wireframe shows where each one sits. The page calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 game details, releases, DLC, sources, saves, and statuses through games api + storage api + saves api
- [ ] #2 Show game / platform / manufacturer assets through games api
- [ ] #3 Show captures for a game / save slot through saves api
- [ ] #4 Add a release of a game through ROM upload, torrent magnet, http link or a source entry through games api
- [ ] #5 Add an update to a release, which creates a new release and keeps the old one, through games api
- [ ] #6 Replace a release of a game through games api
- [ ] #7 release and DLC addition status through games api
- [ ] #8 Download a file of a release or a DLC through games api
- [ ] #9 Choose the release that Play launches, or clear the choice so the most recently added release launches, through games api
- [ ] #10 Correct the identification of a release through games api
- [ ] #11 Choose the file of a PC release that Play starts, from the files of the release, when Gamer found none or found the wrong one, through games api
- [ ] #12 Move storage location of a release through games api
- [ ] #13 Dismiss identification warnings of a release through games api
- [ ] #14 release deletion through games api
- [ ] #15 DLC addition through ROM upload, torrent magnet, http link or a source entry through games api
- [ ] #16 Correct the identification of a DLC through games api
- [ ] #17 Move storage location of a DLC through games api
- [ ] #18 Dismiss identification warnings of a DLC through games api
- [ ] #19 DLC deletion through games api
- [ ] #20 List the source entries matched to the game, with their content type, through games API
- [ ] #21 Upload game / platform / manufacturer assets through games api
- [ ] #22 Delete game / platform / manufacturer assets through games api
- [ ] #23 Download / view capture for a game / save slot through saves api
- [ ] #24 Rename a capture or change its caption through saves api
- [ ] #25 Delete capture for a game / save slot through saves api
<!-- AC:END -->
