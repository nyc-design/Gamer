---
node: 5VBEM3KVFE6APN93YPDCSNP9AB
hint: services/backend/arcade_api/app/api/session_route.py::start_session
author: Coder
---
# Start session logic review

**Purpose:** The user presses Play for one or more games on one of their arcades. The request checks that the arcade is online, and that the games, emulator, save slot, firmware, tools and configurations fit together. It then locks the save slot, stores the session and queues its start commands. It returns the session as "starting". The arcade carries out the commands afterwards, and the session becomes "running" later, when the emulator is up.

A checked row approves the logic of that step, not its implementation. The detailed outline is in [start_session()]. Rows marked "changed" were rewritten after the feedback of 2026-12-15 and are unchecked again. The other checks are the user's, from commit `3fe186d`.

## Flow

- [x] Load the arcade by `arcade_id` and user from the database. Answer 404 if none matches.
- [x] Ask Redis through [find_online_arcades()] whether the arcade's agent is subscribed to its channel. Answer 409 if it is not, and 503 if Redis cannot be asked.
- [ ] Changed: fetch the games from the Library API with [get_games()]. Answer 404 if the user lacks one. The platform of the first game, which is the game launched, becomes the session's platform.
- [ ] Changed: load the emulator from the database. Answer 404 if it is missing, and 422 if it is disabled or [find_platform_support()] finds no entry for the session's platform. Answer 422 if another game is on a platform that is neither the session's platform nor one of that entry's `companion_platforms`. Dolphin's GameCube entry names the Game Boy Advance, for its built-in mGBA.
- [ ] Changed: fetch the save slot from the Saves API with [get_save_slot()]. Answer 404 if it is missing. Answer 422 if the slot belongs to a game that is not in the request, or for a state slot on an emulator that does not support states.
- [ ] Changed: choose the emulator version: the requested one, otherwise the emulator's `default_version`, which is its latest release.
- [x] Find that release with [find_release()] and its package for the arcade's OS and CPU with [find_package()]. Answer 422 if either is missing.
- [ ] Changed: check the firmware with [check_firmware_requirements()], for the session's platform and each companion platform among the games. It compares what RetroBIOS says the emulator needs with what was stored about each of the user's files at upload. Answer 409 naming the files that are missing or not accepted.
- [x] Load each chosen tool from the database. Answer 404 if one is missing, and 422 with the reason that [check_tool_selection()] gives.
- [x] Fill each configuration kind the request left unset with the user's default, through [fill_configuration_defaults()].
- [x] Load each named configuration from the database. Answer 404 if one is missing, and 422 with the reason that [check_session_configuration()] gives.
- [ ] Changed: lock the save slot through the Saves API with [check_out_save_slot()], which returns the ID and hash of the slot's current version. Answer 409 if another session holds the slot. Every check above comes first, so a refused request never leaves a slot locked.
- [ ] Changed: store the session as "starting", with the checkout's base version and hash, through [store_new_session()]. It also returns the arcade's shutdown command that has not finished, if there is one. The session sends the base version and hash back when its save is finalized, and the Saves API marks a branch when they no longer name the slot's current version.
- [x] If storing or a later step fails, release the slot with [release_save_checkout()] and set the session to "failed" before the error is returned.
- [ ] Queue the eight start commands with [queue_start_commands()]: boot, network, mount, cache, configure, stream, apply and launch. Only boot can be claimed at once, and it waits for an unfinished shutdown.
- [x] Publish a nudge on the arcade's Redis channel with [publish_nudge()]. If the agent has gone away, boot expires at its claim deadline and the session fails then.
- [x] Return the session through [build_session_details()], with one stage per command and a connection that is still empty.

The row that refused a second session on an arcade is removed. An arcade can have several sessions, which share its Gamer environment.

## Unresolved decisions

- [ ] A session has one save slot, which belongs to the launched game or is a memory card. A companion game, such as the Game Boy Advance game beside a GameCube game, has no slot of its own in the session yet.
- [ ] How a companion game's file reaches the emulator is not designed. The launch arguments have a `{rom}` placeholder for the launched game only.
- [ ] `default_version` stays a stored field that Gamer sets to the latest release, instead of the newest release being worked out at each start. A stored field lets Gamer hold back a broken release.
- [ ] How the RetroBIOS data reaches the Arcade API (its `retrobios` package, a copy of its database, or a download at build time) is not chosen.
- [ ] Network is a start command of every session, and no other command waits for it.
- [ ] The first apply is a start command, between stream and launch.

[start_session()]: ../../../../services/backend/arcade_api/app/api/session_route.py#L83
[find_online_arcades()]: ../../../../services/backend/arcade_api/app/services/arcades/arcade_status.py#L7
[get_games()]: ../../../../services/backend/arcade_api/app/services/clients/library_client.py#L22
[find_platform_support()]: ../../../../services/backend/arcade_api/app/services/emulators/emulator_support.py#L9
[get_save_slot()]: ../../../../services/backend/arcade_api/app/services/clients/saves_client.py#L34
[find_release()]: ../../../../services/backend/arcade_api/app/services/shared/release_lookup.py#L11
[find_package()]: ../../../../services/backend/arcade_api/app/services/shared/release_lookup.py#L21
[check_firmware_requirements()]: ../../../../services/backend/arcade_api/app/services/firmware/retrobios.py#L46
[check_tool_selection()]: ../../../../services/backend/arcade_api/app/services/tools/tool_selection.py#L12
[fill_configuration_defaults()]: ../../../../services/backend/arcade_api/app/services/configurations/session_configurations.py#L14
[check_session_configuration()]: ../../../../services/backend/arcade_api/app/services/configurations/session_configurations.py#L26
[check_out_save_slot()]: ../../../../services/backend/arcade_api/app/services/clients/saves_client.py#L44
[store_new_session()]: ../../../../services/backend/arcade_api/app/services/sessions/session_commands.py#L9
[release_save_checkout()]: ../../../../services/backend/arcade_api/app/services/clients/saves_client.py#L56
[queue_start_commands()]: ../../../../services/backend/arcade_api/app/services/sessions/session_commands.py#L19
[publish_nudge()]: ../../../../services/backend/arcade_api/app/services/arcades/arcade_nudge.py#L7
[build_session_details()]: ../../../../services/backend/arcade_api/app/services/sessions/session_details.py#L11
