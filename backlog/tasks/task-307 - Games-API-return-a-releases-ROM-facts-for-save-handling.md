---
id: TASK-307
title: 'Games API: return a release''s ROM facts for save handling'
status: To Do
assignee: []
created_date: '2027-01-02T06:40:30Z'
updated_date: '2027-01-02T06:47:25Z'
labels:
  - games_api
  - contracts
dependencies: []
references:
  - .vnoc/nodes/PV/6PY4YWDX5P9AS2HDZCEQTXYEPV/saves-api-capabilities.md
  - https://github.com/nyc-design/Gamer/pull/40
ordinal: 307000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Requested by the Saves API's agent on 2027-01-02, after the user's decision. The Saves API needs facts about the ROM a session plays to place and convert a save with Sigil: the file name the emulator loads the game under, and Sigil's identification of that file (title identifier, save identifier, feature flags and game identifiers). The user decided that the Saves API does not call the Games API. A caller already asks the Games API for the release, so the Games API returns these facts there and the caller passes them on to the Saves API's checkout. A game can have releases with different title identifiers, so the facts belong to the release and not to the game.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The response a caller uses to get a release's files (GET /library/files, and the release in GET /library/{item_id}) carries the ROM facts of that release
- [ ] #2 The field names and types are agreed with the Saves API's checkout request, so a caller passes them on unchanged
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2027-01-02: The capability line is on GET /library/files in pull request 40, with rule 23 of docs/api-conventions.md.
<!-- SECTION:NOTES:END -->
