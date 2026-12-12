# runtime_api/app/services/sessions/session_progress.py

"""What a session does when one of its commands stops running. The Runtime Route calls this, because command results arrive there."""

from app.models.database.session_models import Command


# STUB: advance_session
async def advance_session(command: Command) -> bool:
    """Moves a session forward after one of its commands reached a final status. Returns True when it released or cancelled a command, so the caller knows to nudge the Runtime Agent.

    `command` is the command that just finished, already stored with its final status. Its `session_id` names the session.
    """

    # If the command's kind is "apply" or "action", return False without changing anything, because the session carries on whether or not a configuration change or a tool action worked

    # Read the session and all of its commands, because every decision below depends on which commands have finished and how

    # If a start command (mount, cache, configure or stream) did not succeed while the session is "starting": set the session to "failed" with the command's kind and log tail as the error, cancel the start commands that have not finished, release the save checkout through the Saves API without finalizing, and queue unmount if the mount command succeeded

    # If the launch command finished while the session is "starting" or "running", the emulator exited by itself or crashed: set the session to "stopping" and queue flush and unmount, with no stop command because nothing is left to stop

    # If the stop command finished and the launch command is still claimed, set `cancel_requested` on the launch command, so the agent kills the launch script and anything the emulator left behind

    # If the flush command succeeded, ask the Saves API to finalize the save checkout, which turns the working files into one save version and unlocks the slot

    # If the flush command did not succeed, do not finalize: set the session to "failed" and leave the checkout and its working files in place, so the uploads that did arrive can be recovered instead of becoming a broken save version

    # If the unmount command finished and the session is not "failed", set the session to "ended" and store the time as `ended_at`

    raise NotImplementedError
