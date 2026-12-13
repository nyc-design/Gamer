# runtime_api/app/services/sessions/session_details.py

"""The `SessionDetails` that every Session Route endpoint returns for a session."""

from gamer_shared.contracts.runtime_contracts import SessionDetails

from app.models.database.session_models import Command, Session


# STUB: build_session_details
def build_session_details(session: Session, commands: list[Command]) -> SessionDetails:
    """Builds the `SessionDetails` of one session: the session's own fields, and one stage for each of its start and end commands with that command's status and latest progress marker.

    `session` is the Session record. Its `created_at` becomes `started_at`. `commands` are the session's commands in the order they were queued, which is the order of the stages. Commands of kind "apply" and "action" are left out, because they are not loading stages.
    """

    raise NotImplementedError
