"""Request and response models of the Client API's Emulator Pages Route, one pair per endpoint.

Every class is a stub without fields. The Client API's contracts task fills them in from the capability lines of each endpoint.
They stay in this service because no other Gamer API calls this route.
"""

from pydantic import BaseModel

# GET /emulators


class ListEmulatorsResponse(BaseModel):
    """What `list_emulators` returns."""


# GET /emulators/{emulator_id}


class GetEmulatorResponse(BaseModel):
    """What `get_emulator` returns."""


# PATCH /emulators/{emulator_id}


class UpdateEmulatorRequest(BaseModel):
    """What `update_emulator` takes as its body."""


class UpdateEmulatorResponse(BaseModel):
    """What `update_emulator` returns."""


# PUT /emulators/platforms/{platform}/default


class SetEmulatorPlatformDefaultRequest(BaseModel):
    """What `set_emulator_platform_default` takes as its body."""


class SetEmulatorPlatformDefaultResponse(BaseModel):
    """What `set_emulator_platform_default` returns."""


# POST /emulators/releases


class CreateEmulatorReleaseRequest(BaseModel):
    """What `create_emulator_release` takes as its body."""


class CreateEmulatorReleaseResponse(BaseModel):
    """What `create_emulator_release` returns."""


# GET /emulators/releases/{release_id}


class GetEmulatorReleaseResponse(BaseModel):
    """What `get_emulator_release` returns."""


# POST /emulators/packages


class CreateEmulatorPackageRequest(BaseModel):
    """What `create_emulator_package` takes as its body."""


class CreateEmulatorPackageResponse(BaseModel):
    """What `create_emulator_package` returns."""


# POST /emulators/actions


class CreateEmulatorActionRequest(BaseModel):
    """What `create_emulator_action` takes as its body."""


class CreateEmulatorActionResponse(BaseModel):
    """What `create_emulator_action` returns."""


# PATCH /emulators/actions/{action_id}


class UpdateEmulatorActionRequest(BaseModel):
    """What `update_emulator_action` takes as its body."""


class UpdateEmulatorActionResponse(BaseModel):
    """What `update_emulator_action` returns."""


# POST /emulators/firmware


class CreateEmulatorFirmwareRequest(BaseModel):
    """What `create_emulator_firmware` takes as its body."""


class CreateEmulatorFirmwareResponse(BaseModel):
    """What `create_emulator_firmware` returns."""


# GET /emulators/{emulator_id}/configuration-settings


class ListEmulatorConfigurationSettingsResponse(BaseModel):
    """What `list_emulator_configuration_settings` returns."""


# POST /emulators/configurations


class CreateEmulatorConfigurationRequest(BaseModel):
    """What `create_emulator_configuration` takes as its body."""


class CreateEmulatorConfigurationResponse(BaseModel):
    """What `create_emulator_configuration` returns."""


# GET /emulators/configurations/{configuration_id}


class GetEmulatorConfigurationResponse(BaseModel):
    """What `get_emulator_configuration` returns."""


# PATCH /emulators/configurations/{configuration_id}


class UpdateEmulatorConfigurationRequest(BaseModel):
    """What `update_emulator_configuration` takes as its body."""


class UpdateEmulatorConfigurationResponse(BaseModel):
    """What `update_emulator_configuration` returns."""
