"""Emulator Pages Route of the Client API: Serves the Workshop Page, the Emulator Details Page, the Emulator Release Modal, the Emulator Configuration Modal and the Action Modal. Each page or modal has one endpoint that loads what it shows, and the others are its actions.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException

from app.models.contracts.emulator_pages_contracts import (
    CreateEmulatorActionRequest,
    CreateEmulatorActionResponse,
    CreateEmulatorConfigurationRequest,
    CreateEmulatorConfigurationResponse,
    CreateEmulatorFirmwareRequest,
    CreateEmulatorFirmwareResponse,
    CreateEmulatorPackageRequest,
    CreateEmulatorPackageResponse,
    CreateEmulatorReleaseRequest,
    CreateEmulatorReleaseResponse,
    GetEmulatorConfigurationResponse,
    GetEmulatorReleaseResponse,
    GetEmulatorResponse,
    ListEmulatorConfigurationSettingsResponse,
    ListEmulatorsResponse,
    SetEmulatorPlatformDefaultRequest,
    SetEmulatorPlatformDefaultResponse,
    UpdateEmulatorActionRequest,
    UpdateEmulatorActionResponse,
    UpdateEmulatorConfigurationRequest,
    UpdateEmulatorConfigurationResponse,
    UpdateEmulatorRequest,
    UpdateEmulatorResponse,
)

router = APIRouter(prefix="/api", tags=["emulator-pages-route"])


# STUB: list_emulators
@router.get("/emulators")
async def list_emulators() -> ListEmulatorsResponse:
    """Stub for `GET /emulators`.

    Workshop Page: List the emulators Gamer ships a definition for, with whether each has a release
    Workshop Page: List the runners that start PC games, such as Proton and Steam, which are emulators of the kind runner
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_emulator
@router.get("/emulators/{emulator_id}")
async def get_emulator(emulator_id: str) -> GetEmulatorResponse:
    """Stub for `GET /emulators/{emulator_id}`.

    Emulator Details Page: Show emulator details and releases
    Emulator Details Page: Show the platforms the emulator runs, with the core and whether the emulator is the default for each
    Emulator Details Page: List the actions the emulator offers during play, such as save state, with the platforms each is limited to
    Emulator Details Page: Mark which actions Gamer ships and which the user added
    Emulator Details Page: Mark which shipped actions are common actions, which a hotkey profile binds once for every emulator
    Emulator Details Page: List required and added firmware files
    Emulator Details Page: List emulator configurations
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_emulator
@router.patch("/emulators/{emulator_id}")
async def update_emulator(
    emulator_id: str, body: UpdateEmulatorRequest
) -> UpdateEmulatorResponse:
    """Stub for `PATCH /emulators/{emulator_id}`.

    Emulator Details Page: Set the default release of the emulator
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: set_emulator_platform_default
@router.put("/emulators/platforms/{platform}/default")
async def set_emulator_platform_default(
    platform: str, body: SetEmulatorPlatformDefaultRequest
) -> SetEmulatorPlatformDefaultResponse:
    """Stub for `PUT /emulators/platforms/{platform}/default`.

    Emulator Details Page: Make the emulator the default for a platform
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_emulator_release
@router.post("/emulators/releases")
async def create_emulator_release(
    body: CreateEmulatorReleaseRequest,
) -> CreateEmulatorReleaseResponse:
    """Stub for `POST /emulators/releases`.

    Emulator Release Modal: Add a release, which takes its launch command and action triggers from Gamer's definition
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_emulator_release
@router.get("/emulators/releases/{release_id}")
async def get_emulator_release(release_id: str) -> GetEmulatorReleaseResponse:
    """Stub for `GET /emulators/releases/{release_id}`.

    Emulator Release Modal: Show a release with its packages for each operating system and CPU
    Emulator Release Modal: Show the launch command Gamer runs for a release, read-only
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_emulator_release
@router.delete("/emulators/releases/{release_id}", status_code=204)
async def delete_emulator_release(release_id: str) -> None:
    """Stub for `DELETE /emulators/releases/{release_id}`.

    Emulator Details Page: Delete emulator release
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_emulator_package
@router.post("/emulators/packages")
async def create_emulator_package(
    body: CreateEmulatorPackageRequest,
) -> CreateEmulatorPackageResponse:
    """Stub for `POST /emulators/packages`.

    Emulator Release Modal: Add a package for one operating system and CPU, with its executable path and whether it is unpacked
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_emulator_package
@router.delete("/emulators/packages/{package_id}", status_code=204)
async def delete_emulator_package(package_id: str) -> None:
    """Stub for `DELETE /emulators/packages/{package_id}`.

    Emulator Release Modal: Remove a package
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_emulator_action
@router.post("/emulators/actions")
async def create_emulator_action(
    body: CreateEmulatorActionRequest,
) -> CreateEmulatorActionResponse:
    """Stub for `POST /emulators/actions`.

    Action Modal: Add an action to an emulator, next to the actions Gamer ships, as a key press with modifiers or a command
    Action Modal: Reject an action whose name one of Gamer's actions uses, or whose key one of Gamer's action triggers uses
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_emulator_action
@router.patch("/emulators/actions/{action_id}")
async def update_emulator_action(
    action_id: str, body: UpdateEmulatorActionRequest
) -> UpdateEmulatorActionResponse:
    """Stub for `PATCH /emulators/actions/{action_id}`.

    Action Modal: Modify an action the user added to an emulator
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_emulator_action
@router.delete("/emulators/actions/{action_id}", status_code=204)
async def delete_emulator_action(action_id: str) -> None:
    """Stub for `DELETE /emulators/actions/{action_id}`.

    Emulator Details Page: Delete an action the user added to an emulator
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_emulator_firmware
@router.post("/emulators/firmware")
async def create_emulator_firmware(
    body: CreateEmulatorFirmwareRequest,
) -> CreateEmulatorFirmwareResponse:
    """Stub for `POST /emulators/firmware`.

    Emulator Details Page: Add firmware file
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_emulator_firmware
@router.delete("/emulators/firmware/{firmware_id}", status_code=204)
async def delete_emulator_firmware(firmware_id: str) -> None:
    """Stub for `DELETE /emulators/firmware/{firmware_id}`.

    Emulator Details Page: Delete firmware file
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_emulator_configuration_settings
@router.get("/emulators/{emulator_id}/configuration-settings")
async def list_emulator_configuration_settings(
    emulator_id: str,
) -> ListEmulatorConfigurationSettingsResponse:
    """Stub for `GET /emulators/{emulator_id}/configuration-settings`.

    Emulator Configuration Modal: List the fixed set of settings the emulator's definition offers, with the allowed values and default of each
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_emulator_configuration
@router.post("/emulators/configurations")
async def create_emulator_configuration(
    body: CreateEmulatorConfigurationRequest,
) -> CreateEmulatorConfigurationResponse:
    """Stub for `POST /emulators/configurations`.

    Emulator Configuration Modal: Create emulator configuration
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_emulator_configuration
@router.get("/emulators/configurations/{configuration_id}")
async def get_emulator_configuration(
    configuration_id: str,
) -> GetEmulatorConfigurationResponse:
    """Stub for `GET /emulators/configurations/{configuration_id}`.

    Emulator Configuration Modal: Show emulator configuration details
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_emulator_configuration
@router.patch("/emulators/configurations/{configuration_id}")
async def update_emulator_configuration(
    configuration_id: str, body: UpdateEmulatorConfigurationRequest
) -> UpdateEmulatorConfigurationResponse:
    """Stub for `PATCH /emulators/configurations/{configuration_id}`.

    Emulator Configuration Modal: Modify emulator configuration
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_emulator_configuration
@router.delete("/emulators/configurations/{configuration_id}", status_code=204)
async def delete_emulator_configuration(configuration_id: str) -> None:
    """Stub for `DELETE /emulators/configurations/{configuration_id}`.

    Emulator Details Page: Delete emulator configuration
    """
    raise HTTPException(status_code=501, detail="Not implemented")
