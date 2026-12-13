# arcade_api/app/api/arcade_route.py

"""Arcade Route: the endpoints an Arcade Agent calls to get its commands and report on them.

The MongoDB command queue is the source of truth, and Redis carries only a nudge (docs/arcade-architecture.md, Command loop). The agent calls the claim endpoint when it starts, each time its Redis subscription is established again, and on a nudge. It makes no call on a timer, so an arcade with nothing to do never keeps the Arcade API running. A report for a command that the arcade does not have answers 404, which the agent treats as already handled.

How an agent proves which arcade it is has not been designed, so these endpoints have no guard yet.

No Gamer service calls these endpoints, so their contracts stay in this API (`app/models/contracts/command_contracts.py`) and each endpoint passes `NO_GENERATED_CLIENT`, which keeps it out of the generated `ArcadeClient`. The endpoints stay in the OpenAPI schema, which the Rust agent's types can be generated from.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.clients import NO_GENERATED_CLIENT

from app.models.contracts.command_contracts import (
    ClaimCommandsRequest,
    ClaimCommandsResult,
    ReportFinishedRequest,
    ReportMarkersRequest,
)

router = APIRouter(prefix="/api/arcades", tags=["arcade-route"])


# STUB: claim_commands
@router.post("/{arcade_id}/commands/claim", openapi_extra=NO_GENERATED_CLIENT)
async def claim_commands(
    arcade_id: str, body: ClaimCommandsRequest
) -> ClaimCommandsResult:
    """Gives the Arcade Agent every command its arcade holds. Returns the claimed commands, each signed and each saying where its script runs, and the IDs of the commands the agent must cancel.

    `arcade_id` is the arcade the agent runs on. `body` carries the agent's version, which is stored on the arcade.
    """

    # Find the arcade by `arcade_id`, and answer 404 if there is none, so an agent whose arcade the user deleted stops asking

    # Store the current time as the arcade's `last_seen_at` and the agent's version from the request

    # Call `expire_unclaimed_commands` for the arcade first, so an agent that comes back late does not start a session the user was already told had failed; a clean-up command that this queues is claimed by the next step, so no nudge is needed

    # Move to "claimed", in one database update, every command of this arcade that is "released" and whose `claim_deadline_at` is None or still ahead, so two calls that overlap can never both take the same command as new, and a command that passed its deadline in this very moment is not claimed

    # Read every command of this arcade that is "claimed", which includes the ones claimed by earlier calls, so an agent that lost a response or restarted gets them again

    # Give each claimed command its `runs_on` from its kind: "host" for the kinds in `HOST_KINDS`, which start and stop the Gamer environment, and "environment" for every other kind

    # Sign each claimed command with the Ed25519 command signing key over the command ID, the arcade ID, `runs_on`, the SHA-256 of the script and an expiry time `command_expiry_seconds` from now

    # Return the signed commands, together with the IDs of the claimed commands whose `cancel_requested` is set, which the agent kills and reports as cancelled

    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: report_markers
@router.post(
    "/{arcade_id}/commands/{command_id}/markers",
    status_code=204,
    openapi_extra=NO_GENERATED_CLIENT,
)
async def report_markers(
    arcade_id: str, command_id: str, body: ReportMarkersRequest
) -> None:
    """Records the marker lines that a command's script printed, so the frontend can show progress and the server has the script's result. Returns nothing.

    `arcade_id` and `command_id` name the command, which must belong to that arcade. `body` holds the markers in the order the script printed them.
    """

    # Find the command by `command_id` among the commands of `arcade_id` that are "claimed", and answer 404 if there is none, which the agent treats as already handled

    # Store the last "progress" marker of the request as the command's `progress`, replacing the one before it, because the loading screen only shows the latest stage

    # Store the last "result" marker of the request as the command's `result`, replacing an earlier one, because the script's last result marker is its outcome

    # If the command is a session's launch command and its new progress has the stage "running", set the session's status to "running", because that marker is how the server learns the emulator is up

    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: report_finished
@router.post(
    "/{arcade_id}/commands/{command_id}/finished",
    status_code=204,
    openapi_extra=NO_GENERATED_CLIENT,
)
async def report_finished(
    arcade_id: str, command_id: str, body: ReportFinishedRequest
) -> None:
    """Records that a command's script is no longer running, releases the commands that were waiting for it, and moves the command's session forward. Returns nothing.

    `arcade_id` and `command_id` name the command, which must belong to that arcade. `body` says why the script stopped, with its exit code and the end of its output.
    """

    # Find the command by `command_id` among the commands of `arcade_id` that are "claimed", and answer 404 if there is none, so a report that is sent twice changes nothing the second time

    # Work out the command's final status: "cancelled" or "lost" when the agent gave that reason, "succeeded" when the script exited with code 0 and a result marker was recorded, and "failed" for every other exit

    # Store the final status, the exit code, the log tail and the time on the command

    # If the command succeeded, set to "released" every "queued" command of the same arcade whose dependencies have now all succeeded, each with the `claim_deadline_at` that `claim_deadline_for` gives for its kind, counted from now

    # If the command is a "shutdown" command, set to "released" every "queued" boot command that waited for it, with its claim deadline counted from now, whatever the shutdown's final status is, because a shutdown that failed must not keep the arcade from starting sessions

    # If the command belongs to a session, call `advance_session` with it, which decides what the session does next, such as failing the session or finalizing the save

    # If any command was released by the steps above, publish a nudge on the arcade's Redis channel so the agent claims it now

    raise HTTPException(status_code=501, detail="Not implemented")
