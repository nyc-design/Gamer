"""Emulators Route of the Arcade API: Emulators and runners with their releases, packages, actions and configurations. A runner is an emulator of kind runner that starts PC games.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.contracts.arcade_contracts.emulators_contracts import (
    CreateEmulatorActionRequest,
    CreateEmulatorActionResponse,
    CreateEmulatorConfigurationRequest,
    CreateEmulatorConfigurationResponse,
    CreateEmulatorPackageRequest,
    CreateEmulatorPackageResponse,
    CreateEmulatorReleaseRequest,
    CreateEmulatorReleaseResponse,
    GetEmulatorConfigurationResponse,
    GetEmulatorReleaseResponse,
    GetEmulatorResponse,
    ListEmulatorConfigurationsResponse,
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

router = APIRouter(prefix="/api", tags=["emulators-route"])


# STUB: list_emulators
@router.get("/emulators")
async def list_emulators() -> ListEmulatorsResponse:
    """Stub for `GET /emulators`.

    Client API: List emulators
    Client API: List the runners that start PC games, such as Proton and Steam, with their releases. A runner is an emulator whose kind is runner, and the list can be filtered by kind
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_emulator_configurations
@router.get("/emulators/configurations")
async def list_emulator_configurations() -> ListEmulatorConfigurationsResponse:
    """Stub for `GET /emulators/configurations`.

    Client API: List emulator configurations for the emulator given in the query
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_emulator
@router.get("/emulators/{emulator_id}")
async def get_emulator(emulator_id: str) -> GetEmulatorResponse:
    """Stub for `GET /emulators/{emulator_id}`.

    Client API: Get emulator details and releases
    Client API: Show the platforms an emulator runs, with the core and whether the emulator is the default for each
    Client API: List the actions an emulator offers during play, with the platforms each is limited to, whether it is shipped or added by the user, and whether it is a common action
    Client API: List the fixed set of settings an emulator's definition offers, with the allowed values, the default and the releases of each
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_emulator
@router.patch("/emulators/{emulator_id}")
async def update_emulator(
    emulator_id: str, body: UpdateEmulatorRequest
) -> UpdateEmulatorResponse:
    """Stub for `PATCH /emulators/{emulator_id}`.

    Client API: Set the default release of an emulator
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: set_emulator_platform_default
@router.put("/emulators/platforms/{platform}/default")
async def set_emulator_platform_default(
    platform: str, body: SetEmulatorPlatformDefaultRequest
) -> SetEmulatorPlatformDefaultResponse:
    """Stub for `PUT /emulators/platforms/{platform}/default`.

    Client API: Make an emulator the default for a platform
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_emulator_release
@router.post("/emulators/releases")
async def create_emulator_release(
    body: CreateEmulatorReleaseRequest,
) -> CreateEmulatorReleaseResponse:
    """Stub for `POST /emulators/releases`.

    Client API: Add emulator release, which takes its launch command and action triggers from the shipped definition
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_emulator_release
@router.get("/emulators/releases/{release_id}")
async def get_emulator_release(release_id: str) -> GetEmulatorReleaseResponse:
    """Stub for `GET /emulators/releases/{release_id}`.

    Client API: Show a release with its packages and the launch command that is run for it
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_emulator_release
@router.delete("/emulators/releases/{release_id}", status_code=204)
async def delete_emulator_release(release_id: str) -> None:
    """Stub for `DELETE /emulators/releases/{release_id}`.

    Client API: Delete emulator release
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_emulator_package
@router.post("/emulators/packages")
async def create_emulator_package(
    body: CreateEmulatorPackageRequest,
) -> CreateEmulatorPackageResponse:
    """Stub for `POST /emulators/packages`.

    Client API: Add a package for one operating system and CPU, with its executable path and whether it is unpacked
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_emulator_package
@router.delete("/emulators/packages/{package_id}", status_code=204)
async def delete_emulator_package(package_id: str) -> None:
    """Stub for `DELETE /emulators/packages/{package_id}`.

    Client API: Remove a package from a release
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_emulator_action
@router.post("/emulators/actions")
async def create_emulator_action(
    body: CreateEmulatorActionRequest,
) -> CreateEmulatorActionResponse:
    """Stub for `POST /emulators/actions`.

    Client API: Add an action to an emulator as a key press with modifiers or a command
    Client API: Reject an action whose name a shipped action uses, or whose key a shipped action trigger uses
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_emulator_action
@router.patch("/emulators/actions/{action_id}")
async def update_emulator_action(
    action_id: str, body: UpdateEmulatorActionRequest
) -> UpdateEmulatorActionResponse:
    """Stub for `PATCH /emulators/actions/{action_id}`.

    Client API: Modify an action the user added to an emulator
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_emulator_action
@router.delete("/emulators/actions/{action_id}", status_code=204)
async def delete_emulator_action(action_id: str) -> None:
    """Stub for `DELETE /emulators/actions/{action_id}`.

    Client API: Delete an action the user added to an emulator
    Client API: Remove the hotkey bindings of an action when the action is deleted
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_emulator_configuration
@router.post("/emulators/configurations")
async def create_emulator_configuration(
    body: CreateEmulatorConfigurationRequest,
) -> CreateEmulatorConfigurationResponse:
    """Stub for `POST /emulators/configurations`.

    Client API: Create new emulator configuration
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_emulator_configuration
@router.get("/emulators/configurations/{configuration_id}")
async def get_emulator_configuration(
    configuration_id: str,
) -> GetEmulatorConfigurationResponse:
    """Stub for `GET /emulators/configurations/{configuration_id}`.

    Client API: Show emulator configuration details
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_emulator_configuration
@router.patch("/emulators/configurations/{configuration_id}")
async def update_emulator_configuration(
    configuration_id: str, body: UpdateEmulatorConfigurationRequest
) -> UpdateEmulatorConfigurationResponse:
    """Stub for `PATCH /emulators/configurations/{configuration_id}`.

    Client API: Modify emulator configuration
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_emulator_configuration
@router.delete("/emulators/configurations/{configuration_id}", status_code=204)
async def delete_emulator_configuration(configuration_id: str) -> None:
    """Stub for `DELETE /emulators/configurations/{configuration_id}`.

    Client API: Delete emulator configuration
    """
    raise HTTPException(status_code=501, detail="Not implemented")
