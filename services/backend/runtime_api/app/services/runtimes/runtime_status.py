# runtime_api/app/services/runtimes/runtime_status.py

"""Whether a runtime is online. Nothing stores this. It is worked out from the time of the Runtime Agent's last claim call."""

from app.models.database.session_models import Runtime


# STUB: is_runtime_online
def is_runtime_online(runtime: Runtime) -> bool:
    """Returns True when the runtime's agent asked for work within the last two minutes. The agent asks at least every 60 seconds, so two minutes allow it to miss one of those checks.

    `runtime` is the runtime record, whose `last_seen_at` is compared with the current time. A `last_seen_at` of None means the agent has never asked for work, so the runtime is offline.
    """

    raise NotImplementedError
