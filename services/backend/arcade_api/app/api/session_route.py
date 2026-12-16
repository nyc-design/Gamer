# arcade_api/app/api/session_route.py

"""Session Route: starting, following and stopping sessions, for users through the Client API. Arcade Selection also gets its list of the user's arcades here.

A session is a `Session` record plus its commands in the command queue. Starting a session only queues commands; the Arcade Agent runs them, and each result that arrives on the Arcade Route moves the session forward (`app/services/sessions/session_progress.py`).

Nothing here runs on a timer. A command that the agent did not claim before its claim deadline is expired when one of these endpoints next reads the arcade's commands (`app/services/sessions/command_deadlines.py`), which is soon, because the web app polls `get_session` while a session loads.

The acting user arrives as the `X-User-Id` header that the Client API sets. Checking that the caller is the Client API comes with the shared auth code.
"""

from typing import Annotated

from fastapi import APIRouter, Header, HTTPException
from gamer_shared.contracts.arcade_contracts import (
    ArcadeSummary,
    ChangeSessionConfigurationsRequest,
    EnrollmentCode,
    SessionAction,
    SessionDetails,
    StartActionRequest,
    StartSessionRequest,
)

router = APIRouter(prefix="/api/sessions", tags=["session-route"])

UserId = Annotated[str, Header(alias="X-User-Id")]


# STUB: list_arcades
@router.get("/arcades")
async def list_arcades(user_id: UserId) -> list[ArcadeSummary]:
    """Returns the user's arcades for Arcade Selection, ordered by name, each with whether its agent is online, which is the confirmation the Session Builder needs before it starts a session there.

    `user_id` is the acting user, whose arcades are listed.
    """

    # Read every arcade whose `user_id` is the acting user, ordered by name

    # Call `expire_unclaimed_commands` for each arcade, so a session that an arcade never picked up is failed and its save slot is free before the user builds the next session, and publish a nudge with `publish_nudge` for an arcade where it returns True

    # Ask `find_online_arcades` once for all of the arcades, and mark as online each arcade it returns; answer 503 if Redis cannot be asked, because showing every arcade as offline would be wrong

    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_enrollment_code
@router.post("/arcades/enrollment-codes", status_code=201)
async def create_enrollment_code(user_id: UserId) -> EnrollmentCode:
    """Makes a one-time code that turns a machine into one of the user's arcades. The user types the code into a newly installed Arcade Agent, which sends it to the Arcade Route's enroll endpoint. Returns the code and when it stops working.

    `user_id` is the acting user, who will own the arcade.
    """

    # Make a random code of eight letters and digits that are hard to mix up, written in two groups such as "K7M2-9QXD".

    # Store an `EnrollmentCode` with the code as its ID, the acting user and an `expires_at` that is `enrollment_code_ttl_seconds` from now. If a code with that ID already exists, make another one and try again.

    # Return the code and its `expires_at`.

    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: remove_arcade
@router.delete("/arcades/{arcade_id}", status_code=204)
async def remove_arcade(arcade_id: str, user_id: UserId) -> None:
    """Removes one of the user's arcades, which revokes its agent: the agent's next call answers 401 and the agent stops asking. Returns nothing.

    `arcade_id` names the arcade. `user_id` is the acting user, who must own it.
    """

    # Query the database for the arcade matching `arcade_id` and `user_id`, and return 404 if none matches.

    # Return 409 if the arcade has a session that is "starting", "running" or "stopping", because removing the arcade would leave that session's save slot checked out with no agent left to end it.

    # Delete the arcade record, and set to "cancelled" every command of the arcade that is "queued" or "released". The agent's credential is checked against the record, so every later call of that agent answers 401.

    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: start_session
@router.post("", status_code=201)
async def start_session(body: StartSessionRequest, user_id: UserId) -> SessionDetails:
    """Starts a session on one of the user's arcades: checks the choices, checks out the save slots, queues the start commands and nudges the Arcade Agent. Returns the new session with the status "starting". The arcade then carries out the commands, and the session becomes "running" later, when the launch command reports that the emulator is up.

    `body` holds what the Session Builder collected. `user_id` is the acting user, who must own the arcade and the save slots.
    """

    # Query the database for the arcade matching `body.arcade_id` and `user_id`, and return 404 if none matches.

    # Ask `find_online_arcades` whether the arcade's agent is subscribed to the arcade's Redis channel, and return 409 if it is not, because the nudge at the end would reach nobody. Return 503 if Redis cannot be asked.

    # Call the Library API with `get_games` for `user_id` and `body.game_ids`, and return 404 if the user does not have one of the games. The games may be on any platforms.

    # Query the database for the emulator matching `body.emulator_id`, and return 404 if none matches. Return 422 if the emulator is disabled. Take the first game in `body.game_ids` for whose platform `find_platform_support` finds an entry, and return 422 if there is none. That game is the one launched, and its platform is the session's platform. The other games are served in the session's tree, and the user loads them from the emulator.

    # Call the Saves API with `get_save_slot` for `user_id` and each of `body.save_slot_ids`, and return 404 if the user lacks one of the slots. Return 422 if a slot belongs to a game that is not one of `body.game_ids`, if two slots belong to the same game, or if a slot is a state slot and the emulator's entry for the session's platform does not support states.

    # Choose the emulator version: `body.emulator_version` when it is set, and otherwise the emulator's `default_version`, which is its latest release.

    # Look up that version among the emulator's releases with `find_release`, and its package for the arcade's `os` and `arch` with `find_package`. Return 422 if either finds nothing. The arcade's `os` is what its sessions run on, and not the machine's own `host_os`.

    # Check the firmware with `check_firmware_requirements` for the session's platform. It compares what RetroBIOS says the emulator needs with what was stored about each of the user's firmware files when the file was uploaded, so no file is downloaded or hashed here. Return 409 naming the files that are missing or that the emulator does not accept.

    # Query the database for each tool in `body.tools`, and return 404 if one does not exist. Return 422 with the reason `check_tool_selection` gives when a tool is disabled, does not support this emulator, this platform or the arcade's `os`, its options do not fit its `options_schema`, or its chosen release has no package for the arcade's `os` and `arch`.

    # Replace each configuration kind that `body.configurations` leaves as None with the user's default of that kind, through `fill_configuration_defaults`, which reads the user's ConfigurationDefaults from the database.

    # Query the database for each configuration that is now named, among the user's own and Gamer's shared ones, and return 404 if one does not exist. Return 422 with the reason `check_session_configuration` gives when the emulator configuration is for another emulator, or the controller or appearance configuration does not fit the session's platform.

    # Check out each save slot for this session through the Saves API with `check_out_save_slot`. A checkout locks the slot and returns the ID and hash of the slot's current version, and the native paths at which the emulator expects the save's files, which Sigil works out. If another session already holds one of the slots, release the slots checked out so far with `release_save_checkout` and return 409. Every check above comes before this step, so a request that is refused never leaves a slot locked.

    # Store the Session record with the choices above, one `SessionSave` for each checkout and the status "starting" through `store_new_session`, which also returns the arcade's "shutdown" command that has not finished, if there is one.

    # If this step or a later one fails, release every save slot through the Saves API with `release_save_checkout` and set the session to "failed" before answering with the error, so no slot is left locked.

    # Queue the eight start commands with `queue_start_commands`: boot, network, mount, cache, configure, stream, apply and launch. Pass it the unfinished shutdown command that `store_new_session` found, which the boot command must wait for. Only boot can be claimed at once. Each of the others is released when the commands it depends on have succeeded.

    # Publish a nudge on the arcade's Redis channel with `publish_nudge`, so the agent claims the boot command now. If the agent went away since the check at the top, the boot command expires at its claim deadline and the session fails then.

    # Return the session with `build_session_details`: one stage for each queued command, and a connection that is still empty.

    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_sessions
@router.get("")
async def list_sessions(
    user_id: UserId, active_only: bool = True
) -> list[SessionDetails]:
    """Returns the user's sessions, newest first, so the frontend can offer to reconnect to one that is still running.

    `user_id` is the acting user. `active_only` leaves out sessions whose status is "ended" or "failed"; pass False for the session history.
    """

    # Read the acting user's sessions, newest first, leaving out "ended" and "failed" ones when `active_only` is set

    # Read the commands of those sessions in one query and attach them to their sessions as stages, in the order they were queued

    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_session
@router.get("/{session_id}")
async def get_session(session_id: str, user_id: UserId) -> SessionDetails:
    """Returns one session with the status and latest progress of each of its commands, which the frontend polls to show the loading stages.

    `session_id` names the session. `user_id` is the acting user, who must own it.
    """

    # Find the session by `session_id` among the acting user's sessions, and answer 404 if there is none

    # If the session is "starting" or "running", call `expire_unclaimed_commands` for its arcade, which fails the session when the arcade did not claim a start command in time, then read the session again, and publish a nudge with `publish_nudge` if it returned True

    # Read the session's commands in the order they were queued and return the session with `build_session_details`, which gives one stage for each start and end command, and the connection that the player's client needs once the boot, network and stream commands have reported it

    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: stop_session
@router.post("/{session_id}/stop")
async def stop_session(session_id: str, user_id: UserId) -> SessionDetails:
    """Begins ending a session: queues the end commands so the emulator closes, the save uploads and the mount is removed. Returns the session with the status "stopping"; the save is finalized later, when the flush command's result arrives.

    `session_id` names the session. `user_id` is the acting user, who must own it.
    """

    # Find the session by `session_id` among the acting user's sessions, and answer 404 if there is none

    # If the session is already "stopping", "ended" or "failed", return it unchanged, so pressing Stop twice queues nothing new

    # Set the session's status to "stopping"

    # Set to "cancelled" every start, "apply" and "action" command that is still "queued" or "released", and set `cancel_requested` on every such command that is claimed, except launch, because the stop command has to end the emulator before its launch script is killed

    # Queue the end commands for the arcade: stop is "released" only if the launch command was claimed, flush waits for stop when stop was queued, and unmount waits for flush; if the mount command never succeeded there is nothing to end, so set the session to "ended", release the save checkout and call `queue_shutdown_if_idle` instead, because the boot command may already have started the environment

    # Publish a nudge on the arcade's Redis channel so the agent claims the new commands and sees the cancellations

    # Return the session with its stages, now including the end commands

    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: change_session_configurations
@router.patch("/{session_id}/configurations")
async def change_session_configurations(
    session_id: str, body: ChangeSessionConfigurationsRequest, user_id: UserId
) -> SessionDetails:
    """Changes the hotkeys, controller or appearance configuration of a session while it plays, without restarting the emulator. The change is applied on the arcade, so it holds for every client that plays the stream. Returns the session with its new configurations.

    `session_id` names the session. `body` holds the kinds to change; a kind left out stays as it is, and a kind sent as null is turned off. `user_id` is the acting user, who must own the session.
    """

    # Find the session by `session_id` among the acting user's sessions, and answer 404 if there is none

    # Answer 409 if the session is not "starting" or "running", because a session that is stopping or over has no stream left to change

    # For each kind the request names with an ID, find that configuration among the user's own and Gamer's shared ones; answer 404 if it does not exist, and 422 if it is of another kind or a controller or appearance configuration does not fit the session's platform

    # If no named kind differs from what the session already uses, return the session unchanged and queue nothing

    # Answer 409 if the request names an appearance configuration and the session's launch command carried no appearance, because the shader pass can only be changed in an emulator that started with one; the user then has to restart the session

    # Store the new IDs in the session's `configurations`, leaving the emulator configuration and every kind the request left out as they were

    # Queue one "apply" command for the arcade, already "released" and with its claim deadline, whose `ApplyParameters` hold only the changed kinds: the new controller mapping and hotkeys as `pad`, and the new shader presets as `appearance`, or `enabled` false for an appearance that was turned off

    # Publish a nudge on the arcade's Redis channel so the agent claims the command now

    # Return the session with its new configurations

    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: start_action
@router.post("/{session_id}/actions", status_code=201)
async def start_action(
    session_id: str, body: StartActionRequest, user_id: UserId
) -> SessionAction:
    """Asks one of the session's tools, or the emulator, to do something now, such as save the last 30 seconds as a clip or save a state. The action is carried out on the arcade. Returns the new action with the status "released"; its progress and result arrive later and are read with `list_actions`.

    `session_id` names the session. `body` names the tool, or no tool for an emulator action, the action and its parameters. `user_id` is the acting user, who must own the session.
    """

    # Find the session by `session_id` among the acting user's sessions, and answer 404 if there is none

    # Answer 409 if the session's status is not "running", because a tool or an emulator that is not up cannot act

    # For a tool action, find the tool among the session's selected tools and the action among the tool's `actions` for the session's platform; answer 404 if the session does not use that tool or the tool has no such action, and 422 if the action has no `key`, because version 1 of the action procedure cannot run a tool's own script

    # When `tool_id` is None, find the action among the session emulator's `actions` for the session's platform, and otherwise among `SESSION_ACTIONS`, the actions every session has; answer 404 if neither has it

    # Check the request's parameters against the action's `parameters_schema`, or for an action from `SESSION_ACTIONS` against `ActionParameters`, and answer 422 naming the first parameter that does not fit

    # Queue one "action" command for the arcade, already "released" and with its claim deadline, with the tool, the action name and the parameters stored on it; an action with a `key` becomes the action procedure's "shortcut" with that key, and an action from `SESSION_ACTIONS` is passed on under its own name; the files that "screenshot" and "save_replay" make go into /outputs/captures/ on the session mount

    # Publish a nudge on the arcade's Redis channel so the agent claims the command now

    # Return the action built from the new command

    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_actions
@router.get("/{session_id}/actions")
async def list_actions(session_id: str, user_id: UserId) -> list[SessionAction]:
    """Returns the session's actions, newest first, each with its status, latest progress and result, which the web app polls after starting one.

    `session_id` names the session. `user_id` is the acting user, who must own it.
    """

    # Find the session by `session_id` among the acting user's sessions, and answer 404 if there is none

    # Call `expire_unclaimed_commands` for the session's arcade, so an action the arcade never picked up is shown as "expired" instead of waiting

    # Read the session's commands of kind "action", newest first, and return each as an action with its status, latest progress marker and result marker

    raise HTTPException(status_code=501, detail="Not implemented")
