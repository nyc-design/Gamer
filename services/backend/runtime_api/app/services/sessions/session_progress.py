# runtime_api/app/services/sessions/session_progress.py

"""What a session does when one of its commands stops running, and what a runtime does when its last session is over. The Runtime Route calls `advance_session`, because command results arrive there."""

from app.models.database.session_models import Command


# STUB: advance_session
async def advance_session(command: Command) -> bool:
    """Moves a session forward after one of its commands reached a final status. Returns True when it released, queued or cancelled a command, so the caller knows to nudge the Runtime Agent.

    `command` is the command that just finished, already stored with its final status. Its `session_id` names the session.
    """

    # If the command's kind is "apply" or "action", return False without changing anything, because the session carries on whether or not a configuration change or an action worked

    # Read the session and all of its commands, because every decision below depends on which commands have finished and how

    # If a start command (boot, mount, cache, configure or stream) did not succeed while the session is "starting": set the session to "failed" with the command's kind and log tail as the error, cancel the start commands that have not finished, and release the save checkout through the Saves API without finalizing; then queue unmount if the mount command succeeded, and otherwise call `queue_shutdown_if_idle`, because nothing of the session is left in the environment

    # If the launch command finished while the session is "starting" or "running", the emulator exited by itself or crashed: set the session to "stopping" and queue flush and unmount, with no stop command because nothing is left to stop

    # If the stop command finished and the launch command is still claimed, set `cancel_requested` on the launch command, so the agent kills the launch script and anything the emulator left behind

    # If the flush command succeeded, ask the Saves API to finalize the save checkout, which turns the working files into one save version and unlocks the slot

    # If the flush command did not succeed, do not finalize: set the session to "failed" and leave the checkout and its working files in place, so the uploads that did arrive can be recovered instead of becoming a broken save version; queue neither unmount nor shutdown, because the session's rclone still holds the save uploads that failed and keeps trying to send them

    # If the unmount command finished: when the session is not "failed", set it to "ended" and store the time as `ended_at`; then call `queue_shutdown_if_idle` whether or not the session failed, because this session no longer needs the environment

    raise NotImplementedError


# STUB: queue_shutdown_if_idle
async def queue_shutdown_if_idle(runtime_id: str) -> bool:
    """Queues a "shutdown" command for a runtime whose shared Gamer environment no session needs any more. Returns True when it queued one, so the caller knows to nudge the Runtime Agent.

    `runtime_id` names the runtime on which a session just reached "ended" or "failed".
    """

    # Do the steps below in one database transaction that also writes the runtime record, and have `start_session` store its Session record in a transaction that writes the same record, so a session that starts at the same moment is either seen here or finds the shutdown command and waits for it

    # Return False if any session of the runtime is "starting", "running" or "stopping", because that session still needs the environment

    # Return False if a "failed" session of the runtime has a flush command that did not succeed and no unmount command that succeeded, because its rclone is still running in the environment and holds save uploads that have not reached the server

    # Return False if the runtime already has a "shutdown" command that has not reached a final status, so two sessions that end together queue only one

    # Queue one "shutdown" command for the runtime, already "released" and with no session, whose script stops the Gamer environment; on a machine that is itself the environment the script stops nothing

    raise NotImplementedError
