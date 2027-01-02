---
id: TASK-283
title: Source Addition Modal
status: To Do
assignee: []
created_date: '2027-01-02T00:01:23Z'
labels:
  - frontend
  - page
dependencies:
  - TASK-161
  - TASK-162
references:
  - .excalidraw/mobile/source-addition-modal.excalidraw
  - ./.vnoc/nodes/HE/10F2EDE142EPK4XC8F8GS44ZHE/client-api-capabilities.md
ordinal: 283000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Source Addition Modal of the web app is not built yet. Each acceptance criterion is one capability line of the modal in the Client API's capability note, and the wireframe shows where each one sits. The modal calls only Client API endpoints, so this task depends on their endpoint tasks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Add a game source that is a feed in a supported format, by its address, through Games API
- [ ] #2 Add a game source that is a catalog file in a supported format, by uploading the file, through Games API
- [ ] #3 Show that a feed or uploaded file is in no supported format, with the list of supported formats, through Games API
- [ ] #4 Add a game source that is a single link or a torrent, by its address, magnet link or torrent file, through Games API
- [ ] #5 Show how many entries the new source has, and how many are matched, need review or are unresolved, through Games API
- [ ] #6 Change the name, address or catalog file of a game source, and show the entry counts again when the address or file changed, through Games API
<!-- AC:END -->
