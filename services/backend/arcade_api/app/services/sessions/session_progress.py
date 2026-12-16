# arcade_api/app/services/sessions/session_progress.py

"""What a session does when one of its commands reaches a final status, and what an arcade does when its last session is over. The Arcade Route calls `advance_session`, because command results arrive there, and so does `expire_unclaimed_commands`, for a command the Arcade Agent never claimed."""

from app.models.database.session_models import Command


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
