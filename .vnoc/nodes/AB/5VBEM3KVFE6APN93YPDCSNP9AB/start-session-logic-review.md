---
node: 5VBEM3KVFE6APN93YPDCSNP9AB
hint: services/backend/arcade_api/app/api/session_route.py::start_session
author: Coder
---
# Start session logic review

**Purpose:** The user presses Play for one or more games on one of their arcades. The request checks that the arcade is online, and that the games, emulator, save slot, firmware, tools and configurations fit together. It then locks the save slot, stores the session and queues its start commands. It returns the session as "starting". The arcade carries out the commands afterwards, and the session becomes "running" later, when the emulator is up.

A checked row approves the logic of that step, not its implementation. The detailed outline is in [start_session()]. Rows marked "changed" were rewritten after the two rounds of feedback on 2026-12-15 and are unchecked again. The other checks are the user's, from commit `3fe186d`.

## Flow

- [x] Load the arcade by `arcade_id` and user from the database. Answer 404 if none matches.
- [x] Ask Redis through [find_online_arcades()] whether the arcade's agent is subscribed to its channel. Answer 409 if it is not, and 503 if Redis cannot be asked.
- [ ] Changed: fetch the launch game and the other games from the Library API with [get_games()]. Answer 404 if the user lacks one. The other games may be on any platforms.
- [ ] New, and checked first: when the launch game's source is not "rom", the session plays a PC game, and the request's emulator is ignored. Ask `find_runner()` (`app/services/runners/runner_methods.py`) for the enabled runner that starts games of that source and platform, and answer 422 if there is none. Answer 409 for a "steam" game when the user has no Steam login.
- [ ] Changed: otherwise the launch game runs in an emulator. Answer 422 if the request names none. Load the emulator from the database. Answer 404 if it is missing, and 422 if it is disabled or if [find_platform_support()] finds no entry for the launch game's platform. That platform is the session's platform.
- [ ] Changed: fetch each chosen save slot from the Saves API with [get_save_slot()]. Answer 404 if one is missing. Answer 422 if a slot belongs to a game that is not in the request, if two slots belong to one game, or for a state slot on an emulator that does not support states.
- [ ] New: answer 422 when a slot of the launch game has a `required_emulator` that is not the session's emulator. A PC game has no emulator, so such a slot is always refused there. A slot of another game is not checked.
- [ ] New: answer 409 when the Saves API reports any chosen slot as `checked_out`. This comes before the first checkout, so nothing is locked.
- [ ] Changed: choose the emulator version: the requested one, otherwise the emulator's `default_version`, which is its latest release. A runner always gets its `default_version`, which is None for a runner that is part of the Gamer image.
- [ ] Changed (a runner with no releases skips this step): find that release with [find_release()] and its package for the arcade's OS and CPU with [find_package()]. Answer 422 if either is missing.
- [ ] Changed (skipped for a PC game): check the firmware for the session's platform with [check_firmware_requirements()]. It compares what RetroBIOS says the emulator needs with what was stored about each of the user's files at upload. Answer 409 naming the files that are missing or not accepted.
- [x] Load each chosen tool from the database. Answer 404 if one is missing, and 422 with the reason that [check_tool_selection()] gives.
- [ ] Changed: fill each configuration kind the request left unset with Gamer's own default of that kind that fits the session, through [fill_configuration_defaults()]. The user's preferred configurations are kept by the Client API and arrive in the request.
- [x] Load each named configuration from the database. Answer 404 if one is missing, and 422 with the reason that [check_session_configuration()] gives.
- [ ] Changed: lock each save slot through the Saves API with [check_out_save_slot()], which returns the ID and hash of the slot's current version and the save's native paths. A slot of the launch game is checked out for the session's emulator, a slot of another game for the default emulator of that game's platform (`find_default_emulator()` in `app/services/emulators/emulator_methods.py`), and a slot of a PC game for no emulator. If a checkout fails, release the slots locked so far with [release_save_slot()]. Answer 409 when the Saves API answered 409, because another session took the slot in between. Every check above comes first.
- [ ] Changed: store the session as "starting", with each checkout's base version, hash, native paths, stored file, in-game clock and expiry, through [store_new_session()]. It also returns the arcade's shutdown command that has not finished, if there is one. The WebDAV Route later serves each save at its native paths, and the base version and hash go back to the Saves API at finalize.
- [ ] If storing or a later step fails, release every slot with [release_save_slot()] and set the session to "failed" before the error is returned.
- [ ] Queue the start commands with [queue_start_commands()]: boot, network, mount, cache, configure, stream, apply and launch, with install before launch for a "repack" or "steam" game. Only boot can be claimed at once, and it waits for an unfinished shutdown.
- [x] Publish a nudge on the arcade's Redis channel with [publish_nudge()]. If the agent has gone away, boot expires at its claim deadline and the session fails then.
- [x] Return the session through [build_session_details()], with one stage per command and a connection that is still empty.

The row that refused a second session on an arcade is removed. An arcade can have several sessions, which share its Gamer environment.

## Implementation, 2026-12-15

The endpoint is implemented under its outline comments, at the user's instruction of 2026-12-15, and its marker is `IMPLEMENTED`. Three things differ from the outline as it was reviewed:

- A failure after the checkout also sets the session's queued and released commands to "cancelled", so the agent never runs the start of a session that has already failed.
- [find_online_arcades()] raises `PubSubUnavailableError` from `gamer_shared` when Redis cannot be asked, which the endpoint turns into 503. The outline said "the Redis error".
- A save slot that the request names twice is checked out once.

## Unresolved decisions

- [ ] The request names the launch game in `launch_game_id`, apart from `other_game_ids`. Only the launch game decides between a runner and an emulator and is checked against it. The other games are only served in the tree, and a PC game among them is neither installed nor started.
- [ ] A save of another game is placed at the native path of the default emulator of that game's platform, whatever emulator the session runs, so a save's path never changes. "Default emulator" is a new `is_default` flag on an emulator's `PlatformSupport`, which is my reading of "the default emulator for the game". A state slot is checked against the session's emulator only when it belongs to the launch game.
- [ ] The procedure scripts have no versions. A command's kind names its script (`app/procedures/<kind>.py`), `Command.procedure` is gone, and the envelope's `procedure` field holds the kind.
- [ ] The request holds a list of save slots, at most one for each game, instead of one slot.
- [ ] The other games of a session are only served in the tree. The user loads them from the emulator, because the launch arguments name one game.
- [ ] `default_version` stays a stored field that Gamer sets to the latest release, instead of the newest release being worked out at each start. A stored field lets Gamer hold back a broken release.
- [ ] Firmware uses RetroBIOS's data files with Gamer's own adapter and RomM's upload steps. How the data files reach the Arcade API (a pinned copy in the image, or a download at build time) is not chosen.
- [ ] The cache command gets one package for each game file and firmware file, not only for archives, with the arcade's `cache_budget_gb` as the store's budget. The rule is agreed. It needs a SHA-256 for each game file from the Library API, and a launch procedure that accepts a stored file that is not an archive. Neither is confirmed.
- [ ] PC games are sessions without an emulator. The Library game's `source` ("portable", "repack" or "steam") and platform decide the runner, a record in the new `runners` collection. Installing is its own command, "install", queued only for "repack" and "steam" games. Its parameters are provisional, because Gamer-Arcade has no install script. An emulator configuration and a state slot are refused in a PC session. A tool has a `runners` list beside `emulators`: a tool that lists neither works with every emulator and runner, and a tool that lists any works only with those.
- [ ] The Credentials API holds the user's Steam login and Tailscale credential, given once in the web app. `start_session` answers 409 for a "steam" game when `has_steam_login()` (`app/services/clients/credentials_client.py`, a stand-in) says the user has none. The claim endpoint adds `steam_token` and `tailscale_auth_key` to the secrets of the install, launch and network commands. Decided on 2026-12-17. The Credentials API's routes and the Gamer-Arcade scripts that read the secrets do not exist yet.
- [ ] Network is a start command of every session, and no other command waits for it.
- [ ] The first apply is a start command, between stream and launch.

[start_session()]: ../../../../services/backend/arcade_api/app/api/session_route.py#L118
[find_online_arcades()]: ../../../../services/backend/arcade_api/app/services/arcades/arcade_methods.py#L18
[get_games()]: ../../../../services/backend/arcade_api/app/services/clients/library_client.py#L27
[find_platform_support()]: ../../../../services/backend/arcade_api/app/services/emulators/emulator_methods.py#L10
[get_save_slot()]: ../../../../services/backend/gamer_shared/src/gamer_shared/clients/saves_client.py#L48
[find_release()]: ../../../../services/backend/arcade_api/app/services/shared/release_lookup.py#L11
[find_package()]: ../../../../services/backend/arcade_api/app/services/shared/release_lookup.py#L21
[check_firmware_requirements()]: ../../../../services/backend/arcade_api/app/services/emulators/firmware_methods.py#L49
[check_tool_selection()]: ../../../../services/backend/arcade_api/app/services/tools/tool_methods.py#L15
[fill_configuration_defaults()]: ../../../../services/backend/arcade_api/app/services/configurations/configuration_methods.py#L18
[check_session_configuration()]: ../../../../services/backend/arcade_api/app/services/configurations/configuration_methods.py#L53
[check_out_save_slot()]: ../../../../services/backend/gamer_shared/src/gamer_shared/clients/saves_client.py#L132
[store_new_session()]: ../../../../services/backend/arcade_api/app/services/sessions/session_methods.py#L22
[release_save_slot()]: ../../../../services/backend/gamer_shared/src/gamer_shared/clients/saves_client.py#L148
[queue_start_commands()]: ../../../../services/backend/arcade_api/app/services/sessions/session_methods.py#L44
[publish_nudge()]: ../../../../services/backend/arcade_api/app/services/arcades/arcade_methods.py#L44
[build_session_details()]: ../../../../services/backend/arcade_api/app/services/sessions/session_methods.py#L80
