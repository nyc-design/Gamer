# arcade_api/app/services/sessions/session_methods.py

"""Everything a session does after its request is checked: storing it and queuing its start commands, moving it on when one of its commands finishes, building the `SessionDetails` that the Session Route returns, and the bearer token of its WebDAV tree.

An arcade can play several sessions at once. They share the arcade's Gamer environment, and each has its own systemd slice, mount and work folder there, named after the session's ID.

The Arcade Route calls `advance_session`, because command results arrive there. It also calls `expire_unclaimed_commands` from `command_methods.py`, for a command the Arcade Agent never claimed.

A WebDAV token is valid for as long as its session is, and not for a fixed time, because rclone gets the token once, in the mount command, and cannot fetch a fresh one. The WebDAV Route checks the session's status on every request, so the token stops working when the session has ended or failed and its unmount command has finished.
"""

from gamer_shared.contracts.arcade_contracts import (
    SessionConnection,
    SessionDetails,
    SessionStage,
)

from app.models.database.session_models import Command, Session


# STUB: store_new_session
async def store_new_session(session: Session) -> Command | None:
    """Stores a new session and looks for a "shutdown" command of its arcade that has not reached a final status. Returns that shutdown command, which the session's boot command must wait for, or None when there is none.

    `session` is the complete Session record with the status "starting". The insert and the lookup happen in one database transaction that also writes the arcade record, which is the same record `queue_shutdown_if_idle` writes. So a shutdown that is queued at the same moment either sees this session and is not queued, or is found here.
    """

    # Start a MongoDB transaction on the runtime's database client. `MongoCollection` cannot take part in a transaction yet, so this step needs that added to `gamer_shared`. A transaction also needs a replica set, which MongoDB Atlas is and a plain local test server is not.

    # Inside the transaction, set `updated_at` on the session's arcade record. `queue_shutdown_if_idle` writes the same record in its own transaction, so MongoDB lets only one of the two commit and the other runs again and sees what the first one stored.

    # Inside the transaction, insert the session.

    # Inside the transaction, query the commands for the arcade's command of kind "shutdown" whose status is "queued", "released" or "claimed".

    # Commit, and run the whole transaction again when MongoDB reports a transient conflict.

    # Return the shutdown command that was found, or None.

    raise NotImplementedError


# STUB: queue_start_commands
async def queue_start_commands(
    session: Session, unfinished_shutdown: Command | None
) -> list[Command]:
    """Queues the commands that start a session on its arcade, each with its procedure, such as "mount@1", and the session's values as that procedure's parameters (`app/models/contracts/procedure_contracts.py`). Returns the stored commands in the order boot, network, mount, cache, configure, stream, apply, launch, with install before launch when the launched game's source is "repack" or "steam". So a session starts with eight commands, or nine with install.

    `session` is the stored session. The emulator or the runner, the release, the tools, the configurations and the save slot that the parameters are built from are read from the IDs on it. `unfinished_shutdown` is the arcade's "shutdown" command that has not reached a final status, from `store_new_session`. When it is None the boot command is stored as "released" with the `claim_deadline_at` that `claim_deadline_for` gives, and otherwise boot is stored as "queued" and waits until that shutdown ends.

    Every other command is stored as "queued" and depends on the commands before it: network and mount on boot, cache, configure and stream on mount, apply on stream, install on cache and stream, and launch on cache, configure, apply and install. Install waits for stream so the user can watch a long download or an installer's window in the stream. Nothing depends on network.
    """

    # Build `BootParameters` with the release manifest's URL and SHA-256 from the settings, which is how the server decides which Gamer image and VM runtime the arcade runs.

    # Build `NetworkParameters` with the arcade's name as the tailnet host name.

    # Build `MountParameters` with the session's WebDAV URL, the folders of the native save paths in `session.saves`, the emulator's state folder for the session's platform and "/outputs/captures" as the synced folders, and the platform's `save_upload_delay_seconds` as the write-back time. The WebDAV token is not stored on the command. The claim endpoint adds it as a secret.

    # Build `CacheParameters` with one `CachePackage` for the package of the emulator's or the runner's release for the arcade's `os` and `arch`, which a runner that is part of the Gamer image does not have, one for each selected tool's package, one for each file of each of the session's games, and one for each firmware file that the session's platform uses. A game file that is an ordinary ROM is included too, so a later session on the arcade does not download it again. A package's `install` of "extract" sets `extract`, and "run_from_cache" sets `executable`. A game file that is delivered as an archive sets `extract`, as a "portable" game is. A "steam" game has no file. `store_budget_gb` is the arcade's `cache_budget_gb`. This step needs the Library API to give a SHA-256 for each game file, which is not confirmed. Saves, states, configurations and captures are never packages, because they change.

    # Build `ConfigureParameters` with one file for each config file that the session's emulator configuration generates, from its path under /configs to the path where the emulator reads it under /users.

    # Build `ConfigureParameters` with no files for a session that has a runner, because only emulators have generated config files.

    # Build `StreamParameters` with the script's default pairing time.

    # Build `ApplyParameters` with the session's controller configuration and hotkeys configuration as one `PadMapping`, and `replay_buffer_seconds` from the settings as `replay_seconds`. The appearance is left out, because the launch command carries it.

    # When the launched game's source is "repack", build `InstallParameters` with the game's installer as {package:<sha256>} and the runner's package. When the source is "steam", build them with the game's `steam_app_id`; the claim endpoint adds the user's Steam token as a secret. Both get the arcade's `cache_budget_gb`. No install command is queued for another source. The install script does not exist in Gamer-Arcade yet, so these parameters are provisional.

    # Build `LaunchParameters` by filling the release's `LaunchSpec` for the session: each argument group and environment variable whose placeholders all have a value is kept, with paths written as {mount}/… and the emulator's package as {package:<sha256>}. The launched game and the firmware files are also written as {package:<sha256>}, because the cache command stored them. This needs the launch procedure to accept a cached file that is not an archive, which Gamer-Arcade has not confirmed. A "wraps_emulator" tool's arguments go before the emulator's command. When the session has an appearance configuration, its shader preset becomes `appearance`, with `opengl` set for an emulator that presents with OpenGL. For a session that has a runner, {rom} is the game's executable inside the stored or installed folder, or the Steam app ID, and how a runner's `LaunchSpec` names those is open until Gamer-Arcade has a launch for PC games.

    # Store the eight or nine commands in one insert with the dependencies above, each with a new ID that fits `UNIT_SAFE_ID_PATTERN`, and return them in order.

    raise NotImplementedError


# IMPLEMENTED: build_session_details
def build_session_details(session: Session, commands: list[Command]) -> SessionDetails:
    """Builds the `SessionDetails` of one session: the session's own fields, and one stage for each of its start and end commands with that command's status and latest progress marker.

    `session` is the Session record. Its `created_at` becomes `started_at`. `commands` are the session's commands in the order they were queued, which is the order of the stages. Commands of kind "action" are left out, and so is every "apply" command except the first, which is a start command. The others are not loading stages.

    The session's `connection` is read from the result markers of three of those commands: the boot command's `stream_address`, the network command's `name` and `addresses`, or the `url` of its "needs_approval" progress marker while it waits, and the stream command's `pin` and `port`.
    """

    # Keep the commands that are loading stages: every start and end command. An action is not a stage, and neither is an apply command after the first, which changes a configuration during play.
    stage_commands: list[Command] = []
    seen_apply = False

    for command in commands:
        if command.kind == "action" or (command.kind == "apply" and seen_apply):
            continue

        seen_apply = seen_apply or command.kind == "apply"
        stage_commands.append(command)

    # Read what a player's client needs from the result markers of the boot, network and stream commands. A command that has not succeeded yet leaves its part empty.
    connection = SessionConnection()

    for command in stage_commands:
        result = command.result or {}
        succeeded = command.status == "succeeded"

        if command.kind == "boot" and succeeded:
            connection.local_address = result.get("stream_address")

        elif command.kind == "stream" and succeeded:
            connection.pairing_pin = result.get("pin")
            connection.port = result.get("port")

        elif command.kind == "network":
            if succeeded and result.get("status") == "connected":
                connection.tailnet_name = result.get("name")
                connection.tailnet_addresses = result.get("addresses", [])

            # While the arcade waits to be let into the tailnet, the link is in the progress marker. When the wait ran out, the link is in the result.
            elif (command.progress or {}).get("stage") == "needs_approval":
                connection.tailnet_approval_url = (command.progress or {}).get("url")

            elif result.get("status") == "needs_approval":
                connection.tailnet_approval_url = result.get("url")

    return SessionDetails(
        session_id=session.id,
        status=session.status,
        arcade_id=session.arcade_id,
        game_ids=session.game_ids,
        platform=session.platform,
        emulator_id=session.emulator_id,
        emulator_version=session.emulator_version,
        runner_id=session.runner_id,
        runner_version=session.runner_version,
        save_slot_ids=[save.slot_id for save in session.saves],
        configurations=session.configurations,
        stages=[
            SessionStage(
                kind=command.kind, status=command.status, progress=command.progress
            )
            for command in stage_commands
        ],
        connection=connection,
        error=session.error,
        started_at=session.created_at,
        ended_at=session.ended_at,
    )


# STUB: advance_session
async def advance_session(command: Command) -> bool:
    """Moves a session forward after one of its commands reached a final status. Returns True when it released, queued or cancelled a command, so the caller knows to nudge the Arcade Agent.

    `command` is the command that just reached a final status, already stored with it. Its `session_id` names the session. A command that is "expired" counts as one that did not succeed.
    """

    # If the command's kind is "action" or "network", or it is an "apply" command that the session's launch command does not depend on, return False without changing anything, because the session carries on whether or not an action, the tailnet or a configuration change during play worked

    # Read the session and all of its commands, because every decision below depends on which commands have finished and how

    # If a start command (boot, mount, cache, configure, stream or the first apply) did not succeed while the session is "starting": set the session to "failed" with the command's kind and log tail as the error, or for an "expired" command with the error that the arcade did not answer in time, cancel the start commands that have not finished, and release the save checkout through the Saves API without finalizing; then queue unmount if the mount command succeeded, and otherwise call `queue_shutdown_if_idle`, because nothing of the session is left in the environment

    # If the launch command expired while the session is "starting", treat it as the start command that did not succeed in the step above, because the emulator never ran

    # If the launch command finished any other way while the session is "starting" or "running", the emulator exited by itself or crashed: set the session to "stopping" and queue flush and unmount, with no stop command because nothing is left to stop

    # If the stop command finished and the launch command is still claimed, set `cancel_requested` on the launch command, so the agent kills the launch script and anything the emulator left behind

    # If the flush command succeeded, ask the Saves API to finalize the save checkout, sending each save's base version ID and hash from `session.saves`, which turns the working files into one save version and unlocks the slot

    # If the flush command did not succeed, do not finalize: set the session to "failed" and leave the checkout and its working files in place, so the uploads that did arrive can be recovered instead of becoming a broken save version; queue neither unmount nor shutdown, because the session's rclone still holds the save uploads that failed and keeps trying to send them

    # If the unmount command finished: when the session is not "failed", set it to "ended" and store the time as `ended_at`; then call `queue_shutdown_if_idle` whether or not the session failed, because this session no longer needs the environment

    raise NotImplementedError


# STUB: queue_shutdown_if_idle
async def queue_shutdown_if_idle(arcade_id: str) -> bool:
    """Queues a "shutdown" command for an arcade whose shared Gamer environment no session needs any more. Returns True when it queued one, so the caller knows to nudge the Arcade Agent.

    `arcade_id` names the arcade on which a session just reached "ended" or "failed".
    """

    # Do the steps below in one database transaction that also writes the arcade record, and have `start_session` store its Session record in a transaction that writes the same record, so a session that starts at the same moment is either seen here or finds the shutdown command and waits for it

    # Return False if any session of the arcade is "starting", "running" or "stopping", because that session still needs the environment

    # Return False if a "failed" session of the arcade has a flush command that did not succeed and no unmount command that succeeded, because its rclone is still running in the environment and holds save uploads that have not reached the server

    # Return False if the arcade already has a "shutdown" command that has not reached a final status, so two sessions that end together queue only one

    # Queue one "shutdown" command for the arcade, already "released" and with no session, whose script stops the Gamer environment; on a machine that is itself the environment the script stops nothing

    raise NotImplementedError


# STUB: issue_webdav_token
def issue_webdav_token(session_id: str) -> str:
    """Returns the bearer token for one session's WebDAV tree, which the claim endpoint sends as the mount command's secret `webdav_token`.

    `session_id` names the session the token is scoped to. The token is worked out from the session ID and a server key, so it is the same at every claim and is stored nowhere.
    """

    raise NotImplementedError


# STUB: read_webdav_token
def read_webdav_token(token: str) -> str | None:
    """Returns the ID of the session a WebDAV bearer token belongs to, or None when the token was not made by this service. The WebDAV Route then loads that session and refuses the request when the session is over.

    `token` is the bearer token from a WebDAV request.
    """

    raise NotImplementedError
