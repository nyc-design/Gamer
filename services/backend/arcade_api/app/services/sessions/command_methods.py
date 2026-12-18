# arcade_api/app/services/sessions/command_methods.py

"""What applies to a single command whatever session it belongs to: its claim deadline, and the text of its procedure script.

The claim deadline of a released command, and what happens to a command that the Arcade Agent did not claim in time (docs/arcade-architecture.md, Claim deadline).

Nothing runs on a timer, because the Arcade API is stateless and may have no instance running. A deadline is enforced the next time something reads the arcade's commands: the agent's claim call, or the Session Route when the user looks at a session or at the list of arcades.

A claim deadline only limits how long an unclaimed command stays valid. It does nothing for a command the agent has already claimed, so an arcade that goes away in the middle of a session is not handled here.

The text of the procedure scripts that the Arcade API sends to arcades.

The scripts are in `app/procedures/` of this service, one file per procedure and version, named `<kind>@<version>.py`, such as `mount@1.py`. `gamer_lib.py` beside them holds the helpers every script shares. A script starts those helpers with the line `from gamer_lib import *`, and `load_procedure_script` puts the text of `gamer_lib.py` in place of that line, so the arcade gets one self-contained file. So a deployed Arcade API always sends scripts that were reviewed with it, and needs no network call to get them. A changed procedure gets a new version number and a new file, and the old file stays for the commands that are already queued with it.

The scripts were copied on 2026-12-17 from the Gamer-Arcade repository (`nyc-design/Gamer-Arcade`, `procedures/`, commit aaaa5e8), where they were written and tested. They are changed here from now on, and Gamer-Arcade will test with these files. No "install" script exists yet.
"""

from datetime import datetime
from functools import cache
from pathlib import Path

from gamer_shared.contracts.arcade_contracts import CommandKind

# The folder of the procedure scripts, `app/procedures/`.
PROCEDURES_FOLDER = Path(__file__).parents[2] / "procedures"

# The line in a script that stands for the helpers in `gamer_lib.py`.
SHARED_HELPERS_LINE = "from gamer_lib import *\n"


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


# IMPLEMENTED: load_procedure_script
@cache
def load_procedure_script(procedure: str) -> str:
    """Returns the whole Python file of a procedure, which becomes `SignedCommand.script`. The text of `gamer_lib.py` stands in it in place of the script's `from gamer_lib import *` line, so the file runs on the arcade by itself. The result is kept in memory, because the files do not change while the service runs.

    `procedure` is the name and version stored on a command, such as "mount@1". Raises `LookupError` when this service has no file for it, which means a command was queued for a procedure that has no script here.
    """

    # Refuse a name that is not `<kind>@<version>`, so a name can never point at a file outside the procedures folder.
    kind, separator, version = procedure.partition("@")

    if not (kind.isidentifier() and separator and version.isdecimal()):
        raise LookupError(f"{procedure} is not a procedure name.")

    # Read the script, and raise `LookupError` when there is no file for it.
    script_file = PROCEDURES_FOLDER / f"{procedure}.py"

    if not script_file.is_file():
        raise LookupError(f"There is no script for the procedure {procedure}.")

    script = script_file.read_text()

    # Put the shared helpers in place of the line that imports them.
    if SHARED_HELPERS_LINE not in script:
        raise LookupError(f"The script of {procedure} does not import gamer_lib.")

    shared_helpers = (PROCEDURES_FOLDER / "gamer_lib.py").read_text()

    return script.replace(SHARED_HELPERS_LINE, shared_helpers, 1)
