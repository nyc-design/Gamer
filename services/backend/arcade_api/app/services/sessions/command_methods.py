# arcade_api/app/services/sessions/command_methods.py

"""What applies to a single command whatever session it belongs to: its claim deadline, and the text of its procedure script.

The claim deadline of a released command, and what happens to a command that the Arcade Agent did not claim in time (docs/arcade-architecture.md, Claim deadline).

Nothing runs on a timer, because the Arcade API is stateless and may have no instance running. A deadline is enforced the next time something reads the arcade's commands: the agent's claim call, or the Session Route when the user looks at a session or at the list of arcades.

A claim deadline only limits how long an unclaimed command stays valid. It does nothing for a command the agent has already claimed, so an arcade that goes away in the middle of a session is not handled here.

The text of the procedure scripts that the Arcade API sends to arcades.

The scripts are written and tested in the Gamer-Arcade repository (`nyc-design/Gamer-Arcade`, `procedures/`), whose build writes one self-contained file per procedure. Those built files are copied into `app/procedures/` of this service, named `<name>@<version>.py`, such as `mount@1.py`, and are committed here. So a deployed Arcade API always sends scripts that were reviewed with it, and needs no network call to get them. A changed procedure gets a new version number and a new file, and the old file stays for the commands that are already queued with it.

No script file has been copied yet.
"""

from datetime import datetime

from gamer_shared.contracts.arcade_contracts import CommandKind


# STUB: claim_deadline_for
def claim_deadline_for(kind: CommandKind, released_at: datetime) -> datetime | None:
    """Returns the time until which the Arcade Agent may claim a command, which is stored as the command's `claim_deadline_at` when the command becomes "released". Returns None for a command that has no deadline.

    `kind` is the command's kind. The start kinds ("boot", "mount", "cache", "configure", "stream", "install", "launch"), "apply" and "action" get `released_at` plus `command_claim_timeout_seconds`, because running one of them long after the user asked would be wrong: a session would start on a screen nobody is watching. The end kinds ("stop", "flush", "unmount") and "shutdown" get None, because they clean up, which is still right whenever the arcade comes back, and an expired clean-up would leave an emulator, an rclone or the environment running with no command left to end it.

    `released_at` is the moment the command becomes "released", and not the moment it was queued, so a command that waits for another one does not use up its time while it waits.
    """

    raise NotImplementedError


# STUB: expire_unclaimed_commands
async def expire_unclaimed_commands(arcade_id: str) -> bool:
    """Sets to "expired" every released command of an arcade whose claim deadline has passed, and moves the sessions of those commands forward. Returns True when a command was released or queued as a result, such as an unmount, so the caller knows to nudge the Arcade Agent.

    `arcade_id` names the arcade whose commands are checked. Calling this for an arcade with nothing overdue changes nothing.
    """

    # Read the commands of `arcade_id` that are "released" and whose `claim_deadline_at` is earlier than now

    # Set each of them to "expired" with an update that matches only while the command is still "released", and skip a command the update did not match, so when two calls overlap, or the agent claims at the same moment, exactly one of them decides what happened to the command

    # For each command this call expired that belongs to a session, call `advance_session` with it, which fails a session that was starting and releases its save checkout

    raise NotImplementedError


# STUB: load_procedure_script
def load_procedure_script(procedure: str) -> str:
    """Returns the whole Python file of a procedure, which becomes `SignedCommand.script`.

    `procedure` is the name and version stored on a command, such as "mount@1". Raises `LookupError` when this service has no file for it, which means a command was queued for a procedure that was never copied here.
    """

    raise NotImplementedError
