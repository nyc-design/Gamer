# arcade_api/app/services/arcades/arcade_status.py

"""Whether an arcade is online. Nothing stores this. It is worked out from the time of the Arcade Agent's last claim call."""

from app.models.database.session_models import Arcade


# STUB: is_arcade_online
def is_arcade_online(arcade: Arcade) -> bool:
    """Returns True when the arcade's agent asked for work within the last two minutes. The agent asks at least every 60 seconds, so two minutes allow it to miss one of those checks.

    `arcade` is the arcade record, whose `last_seen_at` is compared with the current time. A `last_seen_at` of None means the agent has never asked for work, so the arcade is offline.
    """

    raise NotImplementedError
