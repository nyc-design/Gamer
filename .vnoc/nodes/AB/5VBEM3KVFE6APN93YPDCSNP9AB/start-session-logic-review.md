---
node: 5VBEM3KVFE6APN93YPDCSNP9AB
hint: services/backend/arcade_api/app/api/session_route.py::start_session
author: Coder
---
# Start session logic review

**Purpose:** The user presses Play for some games on one of their arcades. The request checks that the arcade is online and free, and that the games, emulator, save slot, firmware, tools and configurations fit together. It then locks the save slot, stores the session and queues its start commands. It returns the session as "starting". The arcade carries out the commands afterwards, and the session becomes "running" later, when the emulator is up.

A checked row approves the logic of that step, not its implementation. The detailed outline is in [start_session()].

## Flow

- [ ] Load the arcade by `arcade_id` and user from the database. Answer 404 if none matches.
- [ ] Ask Redis through [find_online_arcades()] whether the arcade's agent is subscribed to its channel. Answer 409 if it is not, and 503 if Redis cannot be asked.
- [ ] Look in the database for a session of this arcade that is starting, running or stopping. Answer 409 naming it if one exists.
- [ ] Fetch the games from the Library API with [get_games()]. Answer 404 if the user lacks one, and 422 if they are not all on one platform. That platform becomes the session's platform.
- [ ] Load the emulator from the database. Answer 404 if it is missing, and 422 if it is disabled or [find_platform_support()] finds no entry for the platform.
- [ ] Fetch the save slot from the Saves API with [get_save_slot()]. Answer 404 if it is missing, and 422 for a state slot on an emulator that does not support states.
- [ ] Choose the emulator version: the requested one, otherwise the version that wrote the slot's current state, otherwise the emulator's default.
- [ ] Find that release with [find_release()] and its package for the arcade's OS and CPU with [find_package()]. Answer 422 if either is missing.
- [ ] Compare the required firmware with the user's firmware files using [find_missing_firmware()]. Answer 409 naming the missing files.
- [ ] Load each chosen tool from the database. Answer 404 if one is missing, and 422 with the reason that [check_tool_selection()] gives.
- [ ] Fill each configuration kind the request left unset with the user's default, through [fill_configuration_defaults()].
- [ ] Load each named configuration from the database. Answer 404 if one is missing, and 422 with the reason that [check_session_configuration()] gives.
- [ ] Lock the save slot through the Saves API with [check_out_save_slot()]. Answer 409 if another session holds it. Every check above comes first, so a refused request never leaves a slot locked.
- [ ] Store the session as "starting" with [store_new_session()]. If the arcade got another session in the meantime, release the slot with [release_save_checkout()] and answer 409.
- [ ] From here on, any failure releases the slot with [release_save_checkout()] and sets the session to "failed" before the error is returned.
- [ ] Queue the eight start commands with [queue_start_commands()]: boot, network, mount, cache, configure, stream, apply and launch. Only boot can be claimed at once.
- [ ] Publish a nudge on the arcade's Redis channel with [publish_nudge()]. If the agent has gone away, boot expires at its claim deadline and the session fails then.
- [ ] Return the session through [build_session_details()], with one stage per command and a connection that is still empty.

## Unresolved decisions

- [ ] One session per arcade is the limit for now, because version 1 of the arcade contract can address only one environment.
- [ ] Network is a start command of every session, and no other command waits for it.
- [ ] The first apply is a start command, between stream and launch.

[start_session()]: ../../../../services/backend/arcade_api/app/api/session_route.py#L83
[find_online_arcades()]: ../../../../services/backend/arcade_api/app/services/arcades/arcade_status.py#L7
[get_games()]: ../../../../services/backend/arcade_api/app/services/clients/library_client.py#L22
[find_platform_support()]: ../../../../services/backend/arcade_api/app/services/emulators/emulator_support.py#L9
[get_save_slot()]: ../../../../services/backend/arcade_api/app/services/clients/saves_client.py#L26
[find_release()]: ../../../../services/backend/arcade_api/app/services/shared/release_lookup.py#L11
[find_package()]: ../../../../services/backend/arcade_api/app/services/shared/release_lookup.py#L21
[find_missing_firmware()]: ../../../../services/backend/arcade_api/app/services/emulators/emulator_support.py#L19
[check_tool_selection()]: ../../../../services/backend/arcade_api/app/services/tools/tool_selection.py#L12
[fill_configuration_defaults()]: ../../../../services/backend/arcade_api/app/services/configurations/session_configurations.py#L14
[check_session_configuration()]: ../../../../services/backend/arcade_api/app/services/configurations/session_configurations.py#L26
[check_out_save_slot()]: ../../../../services/backend/arcade_api/app/services/clients/saves_client.py#L36
[store_new_session()]: ../../../../services/backend/arcade_api/app/services/sessions/session_commands.py#L21
[release_save_checkout()]: ../../../../services/backend/arcade_api/app/services/clients/saves_client.py#L48
[queue_start_commands()]: ../../../../services/backend/arcade_api/app/services/sessions/session_commands.py#L31
[publish_nudge()]: ../../../../services/backend/arcade_api/app/services/arcades/arcade_nudge.py#L7
[build_session_details()]: ../../../../services/backend/arcade_api/app/services/sessions/session_details.py#L11
