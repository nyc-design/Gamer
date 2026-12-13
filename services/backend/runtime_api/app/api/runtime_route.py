# runtime_api/app/api/runtime_route.py

"""Runtime Route: the endpoints a Runtime Agent calls to get its commands and report on them.

The MongoDB command queue is the source of truth, and Redis carries only a nudge (docs/runtime-architecture.md, Command loop). A report for a command that the runtime does not have answers 404, which the agent treats as already handled.

How an agent proves which runtime it is has not been designed, so these endpoints have no guard yet.
"""

from fastapi import APIRouter, HTTPException

from app.models.contracts.command_contracts import (
    ClaimCommandsRequest,
    ClaimCommandsResult,
    ReportFinishedRequest,
    ReportMarkersRequest,
)

router = APIRouter(prefix="/api/runtimes", tags=["runtime-route"])


# STUB: claim_commands
@router.post("/{runtime_id}/commands/claim")
async def claim_commands(
    runtime_id: str, body: ClaimCommandsRequest
) -> ClaimCommandsResult:
    """Gives the Runtime Agent every command that its side of the runtime holds, and records that the runtime is online. Returns the claimed commands, each signed, and the IDs of the commands the agent must cancel.

    `runtime_id` is the runtime the agent runs on. `body` carries the agent's version, which is stored on the runtime, and the sides the agent takes commands for, which decide the command kinds it is given.
    """

    # Find the runtime by `runtime_id`, and answer 404 if there is none, so an agent whose runtime the user deleted stops asking

    # If the request names the "host" side, store the current time as the runtime's `last_seen_at` and the agent's version from the request; a claim from the "environment" side alone stores neither, because the runtime counts as online only while the side that can start the Gamer environment is asking for work

    # Work out the command kinds this agent takes from the sides it names: `HOST_SIDE_KINDS` for "host", every other kind for "environment", and all kinds when it names both

    # Move every command of this runtime that is "released" and of one of those kinds to "claimed" in one database update, so two calls that overlap can never both take the same command as new

    # Read every command of this runtime that is "claimed" and of one of those kinds, which includes the ones claimed by earlier calls, so an agent that lost a response or restarted gets them again; the kinds of the other side are left out, because an agent that was given a command it is not running would report it as lost

    # Sign each claimed command with the Ed25519 command signing key over the command ID, the runtime ID, the SHA-256 of the script and an expiry time `command_expiry_seconds` from now

    # Return the signed commands, together with the IDs of the claimed commands whose `cancel_requested` is set, which the agent kills and reports as cancelled

    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: report_markers
@router.post("/{runtime_id}/commands/{command_id}/markers", status_code=204)
async def report_markers(
    runtime_id: str, command_id: str, body: ReportMarkersRequest
) -> None:
    """Records the marker lines that a command's script printed, so the frontend can show progress and the server has the script's result. Returns nothing.

    `runtime_id` and `command_id` name the command, which must belong to that runtime. `body` holds the markers in the order the script printed them.
    """

    # Find the command by `command_id` among the commands of `runtime_id` that are "claimed", and answer 404 if there is none, which the agent treats as already handled

    # Store the last "progress" marker of the request as the command's `progress`, replacing the one before it, because the loading screen only shows the latest stage

    # Store the last "result" marker of the request as the command's `result`, replacing an earlier one, because the script's last result marker is its outcome

    # If the command is a session's launch command and its new progress has the stage "running", set the session's status to "running", because that marker is how the server learns the emulator is up

    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: report_finished
@router.post("/{runtime_id}/commands/{command_id}/finished", status_code=204)
async def report_finished(
    runtime_id: str, command_id: str, body: ReportFinishedRequest
) -> None:
    """Records that a command's script is no longer running, releases the commands that were waiting for it, and moves the command's session forward. Returns nothing.

    `runtime_id` and `command_id` name the command, which must belong to that runtime. `body` says why the script stopped, with its exit code and the end of its output.
    """

    # Find the command by `command_id` among the commands of `runtime_id` that are "claimed", and answer 404 if there is none, so a report that is sent twice changes nothing the second time

    # Work out the command's final status: "cancelled" or "lost" when the agent gave that reason, "succeeded" when the script exited with code 0 and a result marker was recorded, and "failed" for every other exit

    # Store the final status, the exit code, the log tail and the time on the command

    # If the command succeeded, set to "released" every "queued" command of the same runtime whose dependencies have now all succeeded

    # If the command is a "shutdown" command, set to "released" every "queued" boot command that waited for it, whatever the shutdown's final status is, because a shutdown that failed must not keep the runtime from starting sessions

    # If the command belongs to a session, call `advance_session` with it, which decides what the session does next, such as failing the session or finalizing the save

    # If any command was released by the steps above, publish a nudge on the runtime's Redis channel so the agent claims it without waiting for its 60-second check

    raise HTTPException(status_code=501, detail="Not implemented")
