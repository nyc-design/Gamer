---
node: 23T3MW9QZWR8Z6FWTW8CJT1GN4
hint: services/backend/arcade_api
author: Claude
tags: [plan]
---
# Arcade API third-party services and dependencies

This note lists every outside service, dataset and library the Arcade API would depend on, and for each one the endpoints that use it. The endpoints and their capabilities are in [arcade-api-capabilities.md](arcade-api-capabilities.md).

Every choice here is a proposal from 2026-12-30. Rate limits, terms of use and prices have not been checked. The line format is the one of the Games API note: `- DEP(<third party>, #<Route>: <METHOD /path>, #<DatabaseModel>, …, #<kind>): <text>`, where the kind is `#public-api` for a web service someone else runs, `#dataset` for data we download and keep, and `#library` for a package that runs inside our service. An endpoint that only reads what an earlier call stored has no line.

## Upstash Redis

The hosted Redis that carries the nudge to an Arcade Agent. The Arcade API publishes over REST with the `upstash-redis` package through `gamer_shared.cache.pubsub.RedisPubSub`, and the agent subscribes over TCP (decided 2026-12-15). The nudge only says "claim now", so a lost one delays a command and loses nothing.

### Sessions Route
- DEP(Upstash Redis, #Sessions: POST /sessions, #Command, #public-api): Publish a nudge to the arcade when the session's first commands are released
- DEP(Upstash Redis, #Sessions: POST /sessions/{session_id}/stop, #Command, #public-api): Publish a nudge when the end commands are released
- DEP(Upstash Redis, #Sessions: PATCH /sessions/{session_id}/configurations, #Command, #public-api): Publish a nudge for the command that applies a changed configuration
- DEP(Upstash Redis, #Sessions: POST /sessions/{session_id}/additions, #Command, #public-api): Publish a nudge for the commands that add a game, save slot or tool
- DEP(Upstash Redis, #Sessions: POST /sessions/{session_id}/actions, #Command, #public-api): Publish a nudge for an action command

### Commands Route
- DEP(Upstash Redis, #Commands: POST /arcades/{arcade_id}/commands/{command_id}/finished, #Command, #public-api): Publish a nudge when a finished command releases the commands that waited for it

## RetroBIOS

A data set that lists the firmware and BIOS files each emulator and platform needs, with their names and hashes. It is pinned into the Arcade API image and not downloaded at start, because Cloud Run instances start often (decided 2026-12-15).

### Firmware Route
- DEP(RetroBIOS, #Firmware: GET /firmware, #FirmwareFile, #dataset): List the firmware files each emulator requires, so the page can show which ones are missing
- DEP(RetroBIOS, #Firmware: POST /firmware, #FirmwareFile, #dataset): Recognise an uploaded firmware file by its hash and reject a file that matches nothing

### Sessions Route
- DEP(RetroBIOS, #Sessions: POST /sessions, #Session, #FirmwareFile, #dataset): Name the firmware files the session's emulator needs, so they are put in the session WebDAV or the start is refused

## Signing library

A package for Ed25519 signatures, such as `cryptography`. Every command carries a signed envelope, and the agent runs a script only when the signature is valid. The package is a proposal; the wire format is fixed by the arcade contract in `nyc-design/Gamer-Arcade`.

### Commands Route
- DEP(Signing library, #Commands: POST /arcades/{arcade_id}/commands/claim, #Command, #library): Sign the envelope of each command the agent claims

## jsonschema

The package that validates a tool's options against the schema the tool declares. It was added on 2026-12-15.

### Tools Route
- DEP(jsonschema, #Tools: POST /tools, #Tool, #library): Check that a new tool's option schema is itself a valid schema
- DEP(jsonschema, #Tools: PATCH /tools/{tool_id}, #Tool, #library): Check changed tool settings against the tool's schema

### Sessions Route
- DEP(jsonschema, #Sessions: POST /sessions, #Session, #Tool, #library): Check the options chosen for each tool of the session against the tool's schema

## GitHub Releases

A candidate. Most emulators publish their builds as GitHub releases, so an emulator release could be added by naming a release tag and letting the Arcade API fetch the package for each operating system and CPU, instead of the user uploading files.

### Emulators Route
- DEP(GitHub Releases, #Emulators: POST /emulators/{emulator_id}/releases, #Emulator, #public-api): List the assets of a release tag and fetch the package for each operating system and CPU, with its hash

### Tools Route
- DEP(GitHub Releases, #Tools: POST /tools/{tool_id}/releases, #Tool, #public-api): Fetch the package of a tool release in the same way

## libretro slang shaders

The public collection of shaders that the shader layer of the Gamer image runs. Gamer ships a tested subset of it as its list of shaders. A user's shader preset is one of those shaders with other parameter values, so it adds no file from outside the collection.

### Configurations Route
- DEP(libretro slang shaders, #Configurations: GET /configurations/shaders, #Configuration, #dataset): List the shaders a session can use, from the subset Gamer tested
- DEP(libretro slang shaders, #Configurations: GET /configurations/shaders/{shader_id}, #Configuration, #dataset): Read the parameters of a shader, with range, step and default, from the parameter lines of its files

## Not third parties of the Arcade API

- **Punktfunk, rclone and the emulators** run on the arcade, inside the Gamer image from `nyc-design/Gamer-Arcade`. The Arcade API only puts their settings into commands and returns Punktfunk's connection details.
- **Steam and Tailscale** are reached through the Credentials API, which hands the Arcade API a Steam login or a Tailscale key for a command's secrets.
- **Game, save, emulator and firmware files** are held by the Storage API. The WebDAV Route answers a read with a redirect to a link that the owning API resolved.

## Open questions

1. Is an emulator release fetched from GitHub by tag, or does the user upload the packages? The same question holds for tools.
2. Does the WebDAV Route use a WebDAV package, or does the Arcade API answer the seven methods itself? rclone needs only a small part of WebDAV.
3. Where does the list of controls for controller mappings come from? A candidate is SDL's game controller database.
4. Which signing package is used, and where is the private key kept?
