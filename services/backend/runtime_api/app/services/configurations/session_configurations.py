# runtime_api/app/services/configurations/session_configurations.py

"""The configurations a session uses: filling in the user's defaults, and checking that a chosen configuration fits the session."""

from gamer_shared.contracts.runtime_contracts import SessionConfigurations

from app.models.database.configuration_models import (
    AnyConfiguration,
    ConfigurationKind,
)


# STUB: fill_configuration_defaults
async def fill_configuration_defaults(
    user_id: str, requested: SessionConfigurations, emulator_id: str, platform: str
) -> SessionConfigurations:
    """Returns the session's configurations, with every kind that the request left as None replaced by the user's default of that kind. A kind stays None when the user has no default for it, which means nothing of that kind is applied.

    `user_id` is the user whose `ConfigurationDefaults` record is read. `requested` holds the configuration IDs the request named, which are returned unchanged. `emulator_id` selects the user's default emulator configuration, which is stored per emulator. `platform` selects the user's default controller and appearance configurations, which are stored per platform.
    """

    raise NotImplementedError


# STUB: check_session_configuration
def check_session_configuration(
    configuration: AnyConfiguration,
    kind: ConfigurationKind,
    emulator_id: str,
    platform: str,
) -> str | None:
    """Checks one configuration against the session that would use it. Returns None when the configuration fits, and otherwise one sentence that says why it does not, e.g. "The configuration xbox-gba is for the platform gba, and the session's platform is nds."

    `configuration` is the configuration record. `kind` is the kind the session would use it as, which the record's own `kind` must equal. `emulator_id` is the session's emulator, which an emulator configuration must be for. `platform` is the session's platform, which a controller or appearance configuration must fit, and an emulator configuration too when it names a platform.
    """

    raise NotImplementedError
