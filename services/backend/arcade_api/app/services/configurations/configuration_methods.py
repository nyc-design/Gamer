# arcade_api/app/services/configurations/configuration_methods.py

"""The configurations a session uses: filling in the user's defaults, and checking that a chosen configuration fits the session."""

from gamer_shared.contracts.arcade_contracts import SessionConfigurations

from app.core.runtime import runtime
from app.models.database.configuration_models import (
    AnyConfiguration,
    AppearanceConfiguration,
    ConfigurationKind,
    ControllerConfiguration,
    EmulatorConfiguration,
)


# IMPLEMENTED: fill_configuration_defaults
async def fill_configuration_defaults(
    user_id: str,
    requested: SessionConfigurations,
    emulator_id: str | None,
    platform: str,
) -> SessionConfigurations:
    """Returns the session's configurations, with every kind that the request left as None replaced by the user's default of that kind. A kind stays None when the user has no default for it, which means nothing of that kind is applied.

    `user_id` is the user whose `ConfigurationDefaults` record is read. `requested` holds the configuration IDs the request named, which are returned unchanged. `emulator_id` selects the user's default emulator configuration, which is stored per emulator. With None the session plays a PC game, and no default emulator configuration is filled in. `platform` selects the user's default controller and appearance configurations, which are stored per platform.
    """

    # Read the user's defaults. A user who never set a default has no record, which is the same as a record with no defaults.
    defaults = await runtime.configuration_defaults.find_one({"user_id": user_id})

    if defaults is None:
        return requested

    # Keep each ID the request named, and fill each kind it left as None from the defaults. Hotkeys have one default, the emulator configuration has one for each emulator, and the controller and appearance configurations have one for each platform.
    return SessionConfigurations(
        emulator_configuration_id=requested.emulator_configuration_id
        or (
            defaults.emulator_configuration_ids.get(emulator_id)
            if emulator_id is not None
            else None
        ),
        hotkeys_configuration_id=requested.hotkeys_configuration_id
        or defaults.hotkeys_configuration_id,
        controller_configuration_id=requested.controller_configuration_id
        or defaults.controller_configuration_ids.get(platform),
        appearance_configuration_id=requested.appearance_configuration_id
        or defaults.appearance_configuration_ids.get(platform),
    )


# IMPLEMENTED: check_session_configuration
def check_session_configuration(
    configuration: AnyConfiguration,
    kind: ConfigurationKind,
    emulator_id: str | None,
    platform: str,
) -> str | None:
    """Checks one configuration against the session that would use it. Returns None when the configuration fits, and otherwise one sentence that says why it does not, e.g. "The configuration xbox-gba is for the platform gba, and the session's platform is nds."

    `configuration` is the configuration record. `kind` is the kind the session would use it as, which the record's own `kind` must equal. `emulator_id` is the session's emulator, which an emulator configuration must be for. With None the session plays a PC game, and every emulator configuration is refused. `platform` is the session's platform, which a controller or appearance configuration must fit, and an emulator configuration too when it names a platform.
    """

    # Refuse a configuration of another kind, such as a hotkeys configuration named as the session's controller configuration.
    if configuration.kind != kind:
        return f"The configuration {configuration.id} is a {configuration.kind} configuration, and the session would use it as its {kind} configuration."

    # An emulator configuration holds one emulator's config files, so it must be for the session's emulator, and for the session's platform when it names one.
    if isinstance(configuration, EmulatorConfiguration):
        if emulator_id is None:
            return f"The configuration {configuration.id} is for the emulator {configuration.emulator_id}, and the session plays a PC game."

        if configuration.emulator_id != emulator_id:
            return f"The configuration {configuration.id} is for the emulator {configuration.emulator_id}, and the session's emulator is {emulator_id}."

        if configuration.platform is not None and configuration.platform != platform:
            return f"The configuration {configuration.id} is for the platform {configuration.platform}, and the session's platform is {platform}."

    # A controller configuration maps a pad to one platform's buttons.
    if (
        isinstance(configuration, ControllerConfiguration)
        and configuration.platform != platform
    ):
        return f"The configuration {configuration.id} is for the platform {configuration.platform}, and the session's platform is {platform}."

    # An appearance configuration with no platforms fits every platform.
    if (
        isinstance(configuration, AppearanceConfiguration)
        and configuration.platforms
        and platform not in configuration.platforms
    ):
        return f"The configuration {configuration.id} is for the platforms {', '.join(configuration.platforms)}, and the session's platform is {platform}."

    # A hotkeys configuration fits every session.
    return None
