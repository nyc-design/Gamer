# arcade_api/app/services/sessions/session_commands.py

"""Storing a new session and queuing the commands that start it. What happens after a command finishes is in `session_progress.py`."""

from app.models.database.session_models import Command, Session


# STUB: store_new_session
async def store_new_session(session: Session) -> Command | None:
    """Stores a new session, and looks for a "shutdown" command of the session's arcade that has not reached a final status. Returns that shutdown command, which the session's boot command must wait for, or None when there is none.

    `session` is the complete Session record with the status "starting". Both steps happen in one database transaction that also writes the arcade record, which is the same record `queue_shutdown_if_idle` writes. So a shutdown that is queued at the same moment either sees this session and is not queued, or is found here.
    """

    raise NotImplementedError


# STUB: queue_start_commands
async def queue_start_commands(
    session: Session, unfinished_shutdown: Command | None
) -> list[Command]:
    """Queues the six commands that start a session on its arcade, each with its procedure and the session's values as that procedure's parameters. Returns the stored commands in the order boot, mount, cache, configure, stream, launch.

    `session` is the stored session. The emulator, the release, the tools, the configurations and the save slot that the parameters are built from are read from the IDs on it. `unfinished_shutdown` is the arcade's "shutdown" command that has not reached a final status, from `store_new_session`. When it is None the boot command is stored as "released" with the `claim_deadline_at` that `claim_deadline_for` gives, and otherwise boot is stored as "queued" and waits until that shutdown ends. Every other command is stored as "queued" and depends on the commands before it: mount on boot, cache, configure and stream on mount, and launch on cache, configure and stream.
    """

    raise NotImplementedError
