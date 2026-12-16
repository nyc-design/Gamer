# arcade_api/app/services/sessions/session_details.py

"""The `SessionDetails` that every Session Route endpoint returns for a session."""

from gamer_shared.contracts.arcade_contracts import (
    SessionConnection,
    SessionDetails,
    SessionStage,
)

from app.models.database.session_models import Command, Session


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
