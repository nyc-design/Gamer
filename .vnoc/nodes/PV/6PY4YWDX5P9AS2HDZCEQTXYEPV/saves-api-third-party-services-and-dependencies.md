---
node: 6PY4YWDX5P9AS2HDZCEQTXYEPV
hint: services/backend/saves_api
author: Claude
tags: [plan]
---
# Saves API third-party services and dependencies

This note lists every outside service, dataset and library the Saves API would depend on, and for each one the endpoints that use it. The endpoints and their capabilities are in [saves-api-capabilities.md](saves-api-capabilities.md).

Every choice here is a proposal from 2026-12-30. Rate limits, terms of use and prices have not been checked. The line format is the one of the Games API note: `- DEP(<third party>, #<Route>: <METHOD /path>, #<DatabaseModel>, …, #<kind>): <text>`, where the kind is `#public-api` for a web service someone else runs, `#dataset` for data we download and keep, and `#library` for a package that runs inside our service. An endpoint that only reads what an earlier call stored has no line.

## Sigil

The library `rommapp/argosy-sigil`. It turns the save files an emulator writes into one save unit and back, and gives a save a content hash that is the same for the same files. A save version is stored as one Sigil unit. A save travels to and from a caller as one archive whose paths are relative to the emulator's save root, and only the Saves API runs Sigil (decided 2027-01-02, which replaces the Sigil binary of 2026-12-19). RomM calls it from `backend/adapters/services/sigil.py`.

### Saves Route
- DEP(Sigil, #Saves: POST /slots, #SaveSlot, #SaveVersion, #library): Read an imported save file, recognise its format and turn it into the first version of a new slot
- DEP(Sigil, #Saves: POST /slots/{slot_id}/saves, #SaveVersion, #library): Turn the files of the uploaded archive into one save unit, and compute the content hash that shows whether anything changed since the previous save
- DEP(Sigil, #Saves: POST /checkouts, #SaveVersion, #SaveLease, #library): Turn the current version into the files of the requested emulator, at their paths under that emulator's save root, and name the paths the emulator saves to
- DEP(Sigil, #Saves: GET /versions/{version_id}/export, #SaveVersion, #library): Convert a save version into the files of the emulator the user chose for the download

## Ludusavi Manifest

The data file `mtkennerly/ludusavi-manifest`, built from PCGamingWiki. It lists the save folders and registry keys of PC games by Steam app ID and by title. Sigil does not cover PC games, so this file takes its place for them (decided 2026-12-17).

### Saves Route
- DEP(Ludusavi Manifest, #Saves: POST /checkouts, #SaveVersion, #SaveLease, #dataset): Give the save folders of a PC game, so the session knows where to place the checked out save
- DEP(Ludusavi Manifest, #Saves: POST /slots/{slot_id}/saves, #SaveVersion, #dataset): Say which of the session's files belong to the save of a PC game
- DEP(Ludusavi Manifest, #Saves: POST /slots, #SaveSlot, #SaveVersion, #dataset): Recognise an imported PC save by the folders it holds

## Not third parties of the Saves API

- **Object storage and cloud providers** belong to the Storage API. The Saves API stores and resolves save files and captures through the Storage API's Files Route.
- **Captures** need no third party in the listed capabilities. The arcade makes the screenshot or clip, and the Saves API records it.

## Open questions

1. Which platforms does Sigil convert between emulators, and for which does it only pass the native files through?
2. Registry saves inside a Proton prefix are listed by the Ludusavi Manifest, but nothing decides yet how the arcade collects them.
3. Does a capture need a thumbnail or a transcode on the server? If so, that adds a library such as FFmpeg.
