---
id: TASK-48
title: 'Saves API: contracts'
status: In Progress
assignee:
  - '@feat/saves-api'
created_date: '2027-01-01T23:59:28Z'
updated_date: '2027-01-02T18:28:07Z'
labels:
  - saves_api
  - contracts
dependencies:
  - TASK-47
  - TASK-2
references:
  - services/backend/gamer_shared/src/gamer_shared/contracts/saves_contracts/
  - ./.vnoc/nodes/PV/6PY4YWDX5P9AS2HDZCEQTXYEPV/saves-api-capabilities.md
ordinal: 48000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The request and response classes of the Saves API's endpoints are empty stubs, named after the route functions. The route stubs are already typed with them. An endpoint cannot be outlined until the classes it takes and returns have fields, so every endpoint task of this service depends on this task.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Every request and response class has its fields, each with a type and a one-line description
- [ ] #2 A response holds everything each consumer's capability line says it uses the endpoint for
- [x] #3 No contract exposes a database model directly
- [x] #4 `generate_clients.py` was rerun and `generate_clients.py --check` passes
- [x] #5 Only this service's own contract modules are changed
- [ ] #6 The user has agreed to the contracts
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2027-01-02, from the Arcade API's agent through the user: the Arcade API's Session stores the lease_id, the base version and, after each save, the new version's identifier and branch_id. So CreateSlotSaveResponse needs the new version's version_id and branch_id, and CreateCheckoutResponse needs the lease_id, its expiry, the base version and the file list (file_id, relative path and size of each file).

2027-01-02: Decided with the user (pull request 40, rules 21 to 24 of docs/api-conventions.md). A checkout request names emulator, core, options, profile and the ROM facts of the release; its response has the lease, its expiry, the base version, the paths the emulator saves to and a link to the save archive. A save upload is one raw file or one ZIP with paths relative to the save root. The ROM fact fields are to be agreed with the Games API (TASK-307).

2027-01-02: RomFacts is a request contract now, used by create_checkout, create_slot_save and export_version. create_checkout takes whether the client can set the clock and returns the console clock to start at, and returns no archive link. create_slot_save takes client, console clock and seconds played.

2027-01-02: Fields written on feat/saves-api (pull request 37). Started at the user's request although TASK-2 (Storage API contracts) is not done, so ResolveCaptureResponse (url, expires_at) is provisional. Waiting for the user's agreement, and for the decision on how a file travels for create_slot, create_slot_save, create_capture and export_version, which have their fields but do not carry the file yet. UpdateCheckoutRequest was removed because a renewal sends nothing.

2027-01-02: The user agreed to multipart uploads and a byte response for export_version. Pull request 45 adds JsonPart, FILE_RESPONSE and FilePart to gamer_shared and teaches the client generator both shapes; feat/saves-api contains its branch. create_slot, create_slot_save and create_capture take the request model as JSON in the form field request plus the file, and export_version takes ExportVersionQuery and answers with bytes, so ExportVersionResponse is removed. The user will review the contracts next.
<!-- SECTION:NOTES:END -->
