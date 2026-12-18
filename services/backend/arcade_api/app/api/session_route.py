# arcade_api/app/api/session_route.py

"""Session Route: starting, following and stopping sessions, for users through the Client API. Arcade Selection also gets its list of the user's arcades here.

A session is a `Session` record plus its commands in the command queue. Starting a session only queues commands; the Arcade Agent runs them, and each result that arrives on the Arcade Route moves the session forward (`app/services/sessions/session_methods.py`).

Nothing here runs on a timer. A command that the agent did not claim before its claim deadline is expired when one of these endpoints next reads the arcade's commands (`app/services/sessions/command_methods.py`), which is soon, because the web app polls `get_session` while a session loads.

The acting user arrives as the `X-User-Id` header that the Client API sets. Checking that the caller is the Client API comes with the shared auth code.
"""

from datetime import UTC, datetime
from typing import Annotated, get_args
from uuid import uuid4

import httpx
from fastapi import APIRouter, Header, HTTPException
from gamer_shared.cache.pubsub import PubSubUnavailableError
from gamer_shared.contracts.arcade_contracts import (
    ArcadeSummary,
    ChangeSessionConfigurationsRequest,
    EnrollmentCode,
    SessionAction,
    SessionDetails,
    StartActionRequest,
    StartSessionRequest,
)
from gamer_shared.contracts.saves_contracts import (
    CheckOutSaveSlotRequest,
    SaveSlotSummary,
)

from app.core.runtime import runtime
from app.models.database.configuration_models import ConfigurationKind
from app.models.database.emulator_models import Emulator
from app.models.database.runner_models import Runner
from app.models.database.session_models import Session, SessionSave
from app.models.database.shared_models import Release
from app.services.arcades.arcade_methods import find_online_arcades, publish_nudge
from app.services.clients.credentials_client import has_steam_login
from app.services.clients.library_client import get_games
from app.services.configurations.configuration_methods import (
    check_session_configuration,
    fill_configuration_defaults,
)
from app.services.emulators.emulator_methods import (
    find_default_emulator,
    find_platform_support,
)
from app.services.emulators.firmware_methods import check_firmware_requirements
from app.services.runners.runner_methods import find_runner
from app.services.sessions.session_methods import (
    build_session_details,
    queue_start_commands,
    store_new_session,
)
from app.services.shared.release_lookup import find_package, find_release
from app.services.tools.tool_methods import check_tool_selection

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


# IMPLEMENTED: start_session
@router.post("", status_code=201)
async def start_session(body: StartSessionRequest, user_id: UserId) -> SessionDetails:
    """Starts a session on one of the user's arcades: checks the choices, checks out the save slots, queues the start commands and nudges the Arcade Agent. Returns the new session with the status "starting". The arcade then carries out the commands, and the session becomes "running" later, when the launch command reports that the emulator or the PC game is up.

    `body.launch_game_id` names the game the session starts with. When that game is a PC game, the server chooses the runner from the game's source, and `body.emulator_id` is ignored. A launch game that is not a PC game runs in the emulator that `body.emulator_id` names.

    `body` holds what the Session Builder collected. `user_id` is the acting user, who must own the arcade and the save slots.
    """

    # Query the database for the arcade matching `body.arcade_id` and `user_id`, and return 404 if none matches.

    arcade = await runtime.arcades.find_one({"id": body.arcade_id, "user_id": user_id})

    if arcade is None:
        raise HTTPException(status_code=404, detail="The arcade was not found.")

    # Ask `find_online_arcades` whether the arcade's agent is subscribed to the arcade's Redis channel, and return 409 if it is not, because the nudge at the end would reach nobody. Return 503 if Redis cannot be asked.

    try:
        online_arcades = await find_online_arcades([arcade.id])

    except PubSubUnavailableError as error:
        raise HTTPException(
            status_code=503, detail="Whether the arcade is online could not be checked."
        ) from error

    if arcade.id not in online_arcades:
        raise HTTPException(status_code=409, detail="The arcade is not online.")

    # Call the Library API with `get_games` for `user_id`, `body.launch_game_id` and `body.other_game_ids`, and return 404 if the user does not have one of the games. The other games may be on any platforms.

    game_ids = list(dict.fromkeys([body.launch_game_id, *body.other_game_ids]))
    games = {game.game_id: game for game in await get_games(user_id, game_ids)}
    missing_games = [game_id for game_id in game_ids if game_id not in games]

    if missing_games:
        raise HTTPException(
            status_code=404,
            detail=f"These games are not in the library: {', '.join(missing_games)}.",
        )

    launched_game_id = body.launch_game_id
    launched_game = games[launched_game_id]
    emulator: Emulator | None = None
    runner: Runner | None = None
    # Whichever of the two the session has.
    launcher: Emulator | Runner
    supports_states = False

    # When the launch game's source is not "rom", the session plays a PC game, and `body.emulator_id` is ignored. Ask `find_runner` for the enabled runner that starts games of the launch game's source and platform, and return 422 if there is none. A runner has no save states.

    if launched_game.source != "rom":
        runner = await find_runner(launched_game.source, launched_game.platform)

        if runner is None:
            raise HTTPException(
                status_code=422,
                detail=f"No runner starts {launched_game.source} games for {launched_game.platform}.",
            )

        launcher = runner

        # A "steam" game is downloaded by Steam on the arcade with the user's Steam login, which the Credentials API holds. Ask `has_steam_login`, and return 409 if the user has none, so the session does not fail later at its install command.

        if launched_game.source == "steam" and not await has_steam_login(user_id):
            raise HTTPException(
                status_code=409,
                detail="Log in to Steam in the web app before playing a Steam game.",
            )

    # Otherwise the launch game runs in an emulator. Return 422 if `body.emulator_id` is None. Query the database for the emulator matching it, and return 404 if none matches. Return 422 if the emulator is disabled, or if `find_platform_support` finds no entry for the launch game's platform. The other games are served in the session's tree, and the user loads them from the emulator.

    else:
        if body.emulator_id is None:
            raise HTTPException(
                status_code=422,
                detail=f"The game {launched_game_id} needs an emulator, and none was chosen.",
            )

        emulator = await runtime.emulators.find_one({"id": body.emulator_id})

        if emulator is None:
            raise HTTPException(status_code=404, detail="The emulator was not found.")

        if not emulator.is_enabled:
            raise HTTPException(
                status_code=422, detail=f"The emulator {emulator.id} is disabled."
            )

        platform_support = find_platform_support(emulator, launched_game.platform)

        if platform_support is None:
            raise HTTPException(
                status_code=422,
                detail=f"The emulator {emulator.id} does not run {launched_game.platform}, the platform of the game {launched_game_id}.",
            )

        launcher = emulator
        supports_states = platform_support.capabilities.supports_states

    platform = launched_game.platform
    # None for a PC game, whatever the request named.
    emulator_id = emulator.id if emulator is not None else None

    # The words that name the emulator or the runner in an answer, e.g. "emulator melonds" or "runner proton".
    launcher_name = f"{'emulator' if emulator is not None else 'runner'} {launcher.id}"

    # Call the Saves API with `get_save_slot` for `user_id` and each of `body.save_slot_ids`, and return 404 if the user lacks one of the slots. Return 422 if a slot belongs to a game that is neither the launch game nor one of `body.other_game_ids`, if two slots belong to the same game, or if a slot of the launch game is a state slot and the emulator's entry for the session's platform does not support states, which is always so with a runner. A slot of another game is not checked for states, because the session only places its files.

    save_slots: list[SaveSlotSummary] = []
    games_with_a_slot: set[str] = set()

    for save_slot_id in dict.fromkeys(body.save_slot_ids):
        try:
            save_slot = await runtime.saves_client.get_save_slot(
                save_slot_id, on_behalf_of=user_id
            )

        except httpx.HTTPStatusError as error:
            if error.response.status_code != 404:
                raise

            raise HTTPException(
                status_code=404, detail=f"The save slot {save_slot_id} was not found."
            ) from error

        if save_slot.game_id is not None:
            if save_slot.game_id not in games:
                raise HTTPException(
                    status_code=422,
                    detail=f"The save slot {save_slot_id} belongs to a game that is not in the session.",
                )

            if save_slot.game_id in games_with_a_slot:
                raise HTTPException(
                    status_code=422,
                    detail=f"The game {save_slot.game_id} has more than one save slot in the session.",
                )

            games_with_a_slot.add(save_slot.game_id)

        if (
            save_slot.kind == "state"
            and save_slot.game_id in (None, launched_game_id)
            and not supports_states
        ):
            raise HTTPException(
                status_code=422,
                detail=f"The save slot {save_slot_id} holds a save state, and the {launcher_name} has no save states on {platform}.",
            )

        # A slot has a `required_emulator` when its save only works in one emulator, which is always so for a save state and for a memory card that every game of an emulator shares. Return 422 if a slot of the launch game requires an emulator other than the session's emulator, which is always so when the session plays a PC game. `required_emulator` is compared with the emulator's ID. A slot of another game is not checked, because the session only places its files.

        if (
            save_slot.required_emulator is not None
            and save_slot.game_id in (None, launched_game_id)
            and save_slot.required_emulator != emulator_id
        ):
            raise HTTPException(
                status_code=422,
                detail=f"The save slot {save_slot_id} only works in the emulator {save_slot.required_emulator}, and the session uses the {launcher_name}.",
            )

        save_slots.append(save_slot)

    # Return 409 if another session already holds one of the slots, which the Saves API reports as `checked_out`. This is checked for every slot before any slot is checked out, so the usual refusal locks nothing. Two requests can still pass this check together, and the checkout below settles that case.

    held_slot_ids = [
        save_slot.slot_id for save_slot in save_slots if save_slot.checked_out
    ]

    if held_slot_ids:
        raise HTTPException(
            status_code=409,
            detail=f"Another session holds these save slots: {', '.join(held_slot_ids)}.",
        )

    # Choose the version. For an emulator it is `body.emulator_version` when it is set, and otherwise the emulator's `default_version`, which is its latest release. For a runner it is the runner's `default_version`, which is None for a runner that is part of the Gamer image.

    if emulator is not None:
        version = body.emulator_version or emulator.default_version
    else:
        version = launcher.default_version

    # Look up that version among the releases with `find_release`, and its package for the arcade's `os` and `arch` with `find_package`. Return 422 if either finds nothing. The arcade's `os` is what its sessions run on, and not the machine's own `host_os`. A runner with no releases is part of the Gamer image, so there is nothing to look up.

    if launcher.releases:
        release: Release | None = (
            find_release(launcher.releases, version) if version is not None else None
        )

        if release is None:
            raise HTTPException(
                status_code=422,
                detail=f"The {launcher_name} has no version {version}.",
            )

        if find_package(release, arcade.os, arcade.arch) is None:
            raise HTTPException(
                status_code=422,
                detail=f"Version {version} of the {launcher_name} has no package for {arcade.os} on {arcade.arch}.",
            )

    # For an emulator, check the firmware with `check_firmware_requirements` for the session's platform. It compares what RetroBIOS says the emulator needs with what was stored about each of the user's firmware files when the file was uploaded, so no file is downloaded or hashed here. Return 409 naming the files that are missing or that the emulator does not accept. A PC game needs no firmware.

    if emulator is not None:
        firmware = await check_firmware_requirements(user_id, emulator, platform)

        if firmware.missing or firmware.rejected:
            problems = [f"{file_name} is missing" for file_name in firmware.missing] + [
                f"{file_name} is not a file the emulator accepts"
                for file_name in firmware.rejected
            ]

            raise HTTPException(
                status_code=409,
                detail=f"Firmware for {platform}: {'; '.join(problems)}.",
            )

    # Query the database for each tool in `body.tools`, and return 404 if one does not exist. Return 422 with the reason `check_tool_selection` gives when a tool is disabled, does not support this emulator or runner, this platform or the arcade's `os`, its options do not fit its `options_schema`, or its chosen release has no package for the arcade's `os` and `arch`.

    for selection in body.tools:
        tool = await runtime.tools.find_one({"id": selection.tool_id})

        if tool is None:
            raise HTTPException(
                status_code=404, detail=f"The tool {selection.tool_id} was not found."
            )

        refusal = check_tool_selection(
            tool,
            selection,
            emulator_id,
            runner.id if runner is not None else None,
            platform,
            arcade,
        )

        if refusal is not None:
            raise HTTPException(status_code=422, detail=refusal)

    # Replace each configuration kind that `body.configurations` leaves as None with Gamer's own default of that kind, through `fill_configuration_defaults`. The user's preferred configurations are already in the request, because the Client API keeps them and the Session Builder fills them in. A session that plays a PC game gets no default emulator configuration.

    configurations = await fill_configuration_defaults(
        body.configurations, emulator_id, platform
    )

    # Query the database for each configuration that is now named, among the user's own and Gamer's shared ones, and return 404 if one does not exist. Return 422 with the reason `check_session_configuration` gives when the emulator configuration is for another emulator or the session plays a PC game, or the controller or appearance configuration does not fit the session's platform.

    for kind in get_args(ConfigurationKind):
        configuration_id = getattr(configurations, f"{kind}_configuration_id")

        if configuration_id is None:
            continue

        # A configuration with no user is one that Gamer offers to everyone.
        stored = await runtime.configurations.find_one(
            {"id": configuration_id, "user_id": {"$in": [user_id, None]}}
        )

        if stored is None:
            raise HTTPException(
                status_code=404,
                detail=f"The configuration {configuration_id} was not found.",
            )

        refusal = check_session_configuration(stored.root, kind, emulator_id, platform)

        if refusal is not None:
            raise HTTPException(status_code=422, detail=refusal)

    # Check out each save slot for this session through the Saves API with `check_out_save_slot`. A checkout locks the slot and returns the ID and hash of the slot's current version, and the save's native paths, at which the session's tree serves the save's files and at which changes to the save are watched. If a checkout fails, release the slots checked out so far with `release_save_slot`. Return 409 when the Saves API answered 409, which means that another session took the slot since the `checked_out` check above. Every check above comes before this step, so a request that is refused never leaves a slot locked.

    # The native paths depend on the Sigil emulator that is named in the checkout. For a slot of the launch game it is the session's emulator. For a slot of another game it is the default emulator of that game's platform, from `find_default_emulator`, even though the session does not run that emulator, so the save always lands at the same path and the user can import it by hand. For a slot of a PC game no Sigil emulator is named, and the Saves API takes the paths from the Ludusavi Manifest.

    session_id = uuid4().hex
    saves: list[SessionSave] = []
    # The Sigil emulator for each platform of the other games, looked up once for each platform.
    default_sigil_emulators: dict[str, str | None] = {}

    for save_slot in save_slots:
        slot_game = games.get(save_slot.game_id) if save_slot.game_id else launched_game
        sigil_emulator: str | None = None

        if slot_game is None or slot_game.game_id == launched_game_id:
            sigil_emulator = emulator.sigil_emulator if emulator is not None else None

        elif slot_game.source == "rom":
            if slot_game.platform not in default_sigil_emulators:
                default_emulator = await find_default_emulator(slot_game.platform)
                default_sigil_emulators[slot_game.platform] = (
                    default_emulator.sigil_emulator
                    if default_emulator is not None
                    else None
                )

            sigil_emulator = default_sigil_emulators[slot_game.platform]

        try:
            checkout = await runtime.saves_client.check_out_save_slot(
                save_slot.slot_id,
                CheckOutSaveSlotRequest(
                    session_id=session_id,
                    arcade_id=arcade.id,
                    sigil_emulator=sigil_emulator,
                ),
                on_behalf_of=user_id,
            )

        except Exception as error:
            for held in saves:
                await runtime.saves_client.release_save_slot(
                    held.slot_id, session_id, on_behalf_of=user_id
                )

            if (
                isinstance(error, httpx.HTTPStatusError)
                and error.response.status_code == 409
            ):
                raise HTTPException(
                    status_code=409,
                    detail=f"Another session holds the save slot {save_slot.slot_id}.",
                ) from error

            raise

        saves.append(
            SessionSave(
                slot_id=save_slot.slot_id,
                base_version_id=checkout.base_version_id,
                base_hash=checkout.base_hash,
                native_paths=checkout.native_paths,
                storage_file_id=checkout.storage_file_id,
                fake_time=checkout.fake_time,
                checkout_expires_at=checkout.expires_at,
            )
        )

    # Store the Session record with the choices above, one `SessionSave` for each checkout and the status "starting" through `store_new_session`, which also returns the arcade's "shutdown" command that has not finished, if there is one.
    now = datetime.now(UTC)
    session = Session(
        id=session_id,
        created_at=now,
        updated_at=now,
        user_id=user_id,
        arcade_id=arcade.id,
        game_ids=game_ids,
        launched_game_id=launched_game_id,
        platform=platform,
        emulator_id=emulator.id if emulator is not None else None,
        emulator_version=version if emulator is not None else None,
        runner_id=runner.id if runner is not None else None,
        runner_version=version if runner is not None else None,
        saves=saves,
        tools=body.tools,
        configurations=configurations,
    )

    try:
        unfinished_shutdown = await store_new_session(session)

        # Queue the start commands with `queue_start_commands`: boot, network, mount, cache, configure, stream, apply and launch, with install before launch when the launched game's source is "repack" or "steam". Pass it the unfinished shutdown command that `store_new_session` found, which the boot command must wait for. Only boot can be claimed at once. Each of the others is released when the commands it depends on have succeeded.
        commands = await queue_start_commands(session, unfinished_shutdown)

        # Publish a nudge on the arcade's Redis channel with `publish_nudge`, so the agent claims the boot command now. If the agent went away since the check at the top, the boot command expires at its claim deadline and the session fails then.
        await publish_nudge(arcade.id)

    # If this step or a later one fails, release every save slot through the Saves API with `release_save_slot` and set the session to "failed" before answering with the error, so no slot is left locked.
    except Exception as error:
        failed_at = datetime.now(UTC)

        # The commands are cancelled as well, so the agent never runs the start of a session that has already failed.
        await runtime.commands.update(
            {"session_id": session_id, "status": {"$in": ["queued", "released"]}},
            {"$set": {"status": "cancelled", "updated_at": failed_at}},
        )
        await runtime.sessions.update(
            {"id": session_id},
            {
                "$set": {
                    "status": "failed",
                    "error": f"The session could not be started: {error}",
                    "ended_at": failed_at,
                    "updated_at": failed_at,
                }
            },
        )

        for held in saves:
            await runtime.saves_client.release_save_slot(
                held.slot_id, session_id, on_behalf_of=user_id
            )

        raise

    # Return the session with `build_session_details`: one stage for each queued command, and a connection that is still empty.
    return build_session_details(session, commands)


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

    # For a tool action, find the tool among the session's selected tools and the action among the tool's `actions` for the session's platform; answer 404 if the session does not use that tool or the tool has no such action, and 422 if the action has no `key`, because the action procedure cannot run a tool's own script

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
