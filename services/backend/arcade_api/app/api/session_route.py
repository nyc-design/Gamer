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


# STUB: start_session
@router.post("", status_code=201)
async def start_session(body: StartSessionRequest, user_id: UserId) -> SessionDetails:
    """Starts a session on one of the user's arcades: checks the choices, checks out the save slot, queues the start commands and nudges the Arcade Agent. Returns the new session with the status "starting".

    `body` holds what the Session Builder collected. `user_id` is the acting user, who must own the arcade and the save slot.
    """

    # Find the arcade named in the request among the acting user's arcades, and answer 404 if there is none

    # Answer 409 if `find_online_arcades` does not return the arcade, because no agent is subscribed to its Redis channel and the nudge at the end would reach nobody; answer 503 if Redis cannot be asked

    # Ask the Library API for the requested games with `get_games`, answer 404 if the user does not have one of them, and answer 422 if they are not all on one platform, which becomes the session's platform

    # Find the emulator, answer 404 if there is none, and answer 422 if it is disabled or `find_platform_support` finds that it does not support the session's platform

    # Ask the Saves API for the save slot with `get_save_slot`, and answer 404 if the user has no such slot or 422 if it is a state slot and the emulator does not support states on this platform

    # Choose the emulator release: the requested version, otherwise for a state slot the version that wrote the slot's current state, otherwise the emulator's `default_version`; answer 422 if `find_release` finds no release of that version or `find_package` finds no package in it for the arcade's `os` and `arch`, which are what its sessions run on and not the machine's own `host_os`

    # Compare the emulator's required firmware for the platform with the user's firmware files with `find_missing_firmware`, and answer 409 naming the missing file names if any required file is absent

    # Find each selected tool, answer 404 if there is none, and answer 422 with the reason `check_tool_selection` gives when the tool is disabled, does not support this emulator, this platform or the arcade's `os`, its options do not fit its `options_schema`, or its chosen release does not exist or has no package for the arcade's `os` and `arch`

    # For each of the four configuration kinds (emulator, hotkeys, controller, appearance), take the configuration the request names or otherwise, through `fill_configuration_defaults`, the user's default of that kind from the user's ConfigurationDefaults; answer 404 if a named configuration does not exist for the user, and 422 with the reason `check_session_configuration` gives when the emulator configuration is for another emulator or the controller or appearance configuration does not fit the session's platform

    # Check out the save slot for this session through the Saves API with `check_out_save_slot`, which locks the slot, and answer 409 if another session already holds it

    # Store the Session record with the choices above and the status "starting" through `store_new_session`, in one database transaction that also writes the arcade record and looks for an unfinished "shutdown" command of the arcade, so `queue_shutdown_if_idle` cannot queue a shutdown in between; if this or any later step fails, release the save checkout through the Saves API with `release_save_checkout` before answering with the error, so the slot is not left locked

    # Queue the six start commands for the arcade with `queue_start_commands`, each with its procedure, such as "mount@1", and the session's values as that procedure's parameters (`app/models/contracts/procedure_contracts.py`): boot is "released" with its claim deadline, unless a "shutdown" command of this arcade has not reached a final status yet, in which case boot waits for that shutdown to end; mount waits for boot, cache and configure wait for mount, stream waits for mount, and launch waits for cache, configure and stream; boot starts the Gamer environment that the arcade's sessions share only if it is not already running, so a second session on the arcade passes it at once; configure copies the config files, which hold the emulator configuration and Gamer's fixed controls, action keys and screenshot folder, to where the emulator reads them; stream arms Punktfunk pairing, and its result holds the PIN for the player's client; launch gets the emulator's command with the release's launch spec already filled in, and the appearance's shader preset, because a shader pass can only be changed during play when the emulator started with one

    # Not decided, and so not queued above: the session's controller mapping and hotkeys reach the arcade in an "apply" command that the apply procedure expects once after stream, and a "network" command joins the environment to the user's tailnet; whether either is a start command and a loading stage of every session is open

    # Publish a nudge on the arcade's Redis channel with `publish_nudge` so the agent claims the boot command now; if the agent went away since the check at the top, the boot command expires at its claim deadline and the session fails then, so nothing more is checked here

    # Return the session with one stage per queued command, built by `build_session_details`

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

    # Read the session's start and end commands in the order they were queued, leaving out "apply" and "action" commands, and return each as a stage with its status and latest progress marker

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

    # Store the new IDs in the session's `configurations`, leaving the emulator configuration and every kind the request left out as they were

    # Queue one "apply" command for the arcade, already "released" and with its claim deadline, whose `ApplyParameters` hold only the changed kinds: the new controller mapping and hotkeys as `pad`, and the new shader presets as `appearance`; a session whose emulator was launched without an appearance cannot get one during play, and what this endpoint answers then is not decided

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

    # For a tool action, find the tool among the session's selected tools and the action among the tool's `actions` for the session's platform; answer 404 if the session does not use that tool or the tool has no such action

    # For an emulator action, where `tool_id` is None, find the action among the session emulator's `actions` for the session's platform, and answer 404 if the emulator has no such action

    # Check the request's parameters against the action's `parameters_schema`, and answer 422 naming the first parameter that does not fit

    # Queue one "action" command for the arcade, already "released" and with its claim deadline, with the tool, the action name and the parameters stored on it; an action with a `key` becomes the action procedure's "shortcut" with that key, and "screenshot" and "save_replay" are actions of the procedure itself, whose files go into /outputs/captures/ on the session mount; how a tool's own script is run is not covered by the action procedure at version 1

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
