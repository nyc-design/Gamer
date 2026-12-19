# arcade_api/app/services/configurations/configuration_methods.py

"""The configurations a session uses: filling in Gamer's defaults, and checking that a chosen configuration fits the session."""

from typing import get_args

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
    requested: SessionConfigurations,
    emulator_id: str | None,
    platform: str,
) -> SessionConfigurations:
    """Returns the session's configurations, with every kind that the request left as None replaced by Gamer's own default of that kind. A kind stays None when Gamer has no default that fits the session, which means nothing of that kind is applied.

    `requested` holds the configuration IDs the request named, which are returned unchanged. A user's own preferred configurations are not looked up here, because the Client API keeps them and the Session Builder puts them into the request. `emulator_id` and `platform` are the session's emulator and platform, which a default must fit as `check_session_configuration` says. With an `emulator_id` of None the session plays a PC game, and no default emulator configuration is filled in.
    """

    # Return the request as it is when it names all four kinds, so a complete request reads nothing.
    missing_kinds = [
        kind
        for kind in get_args(ConfigurationKind)
        if getattr(requested, f"{kind}_configuration_id") is None
    ]

    if not missing_kinds:
        return requested

    # Read Gamer's default configurations of the missing kinds, in the order of their IDs so the choice is the same every time.
    system_defaults = await runtime.configurations.find_many(
        {"user_id": None, "is_system_default": True, "kind": {"$in": missing_kinds}},
        sort=[("id", 1)],
    )

    # Fill each missing kind with the first default of that kind that fits the session's emulator and platform.
    filled = requested.model_copy()

    for kind in missing_kinds:
        for stored in system_defaults:
            if (
                check_session_configuration(stored.root, kind, emulator_id, platform)
                is None
            ):
                setattr(filled, f"{kind}_configuration_id", stored.root.id)
                break

    return filled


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
