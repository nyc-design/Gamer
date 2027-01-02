# gamer_shared/clients/arcade_client.py

"""Calls to arcade-api, one method per endpoint, named after its route function.

Generated from arcade-api's OpenAPI schema by
services/backend/scripts/generate_clients.py. Do not edit: change the route or
its contract in ``arcade_contracts``, then regenerate.
"""

from __future__ import annotations

from gamer_shared.contracts.arcade_contracts import CreateArcadeEnrollmentCodeRequest, CreateArcadeEnrollmentCodeResponse, CreateControllerMappingRequest, CreateControllerMappingResponse, CreateEmulatorActionRequest, CreateEmulatorActionResponse, CreateEmulatorConfigurationRequest, CreateEmulatorConfigurationResponse, CreateEmulatorPackageRequest, CreateEmulatorPackageResponse, CreateEmulatorReleaseRequest, CreateEmulatorReleaseResponse, CreateFirmwareRequest, CreateFirmwareResponse, CreateHotkeyProfileBindingRequest, CreateHotkeyProfileBindingResponse, CreateHotkeyProfileRequest, CreateHotkeyProfileResponse, CreateSessionActionRequest, CreateSessionActionResponse, CreateSessionRequest, CreateSessionResponse, CreateShaderPresetRequest, CreateShaderPresetResponse, CreateToolActionRequest, CreateToolActionResponse, CreateToolOptionRequest, CreateToolOptionResponse, CreateToolPackageRequest, CreateToolPackageResponse, CreateToolReleaseRequest, CreateToolReleaseResponse, CreateToolRequest, CreateToolResponse, GetControllerMappingResponse, GetEmulatorConfigurationResponse, GetEmulatorReleaseResponse, GetEmulatorResponse, GetHotkeyProfileResponse, GetSessionResponse, GetShaderPresetResponse, GetShaderResponse, GetToolReleaseResponse, GetToolResponse, ListArcadesResponse, ListControllerMappingControlsResponse, ListControllerMappingsResponse, ListEmulatorConfigurationsResponse, ListEmulatorsResponse, ListFirmwareResponse, ListHotkeyProfileActionsResponse, ListHotkeyProfilesResponse, ListSessionActionsResponse, ListSessionsResponse, ListShaderPresetsResponse, ListShadersResponse, ListToolsResponse, SetEmulatorPlatformDefaultRequest, SetEmulatorPlatformDefaultResponse, StopSessionResponse, UpdateControllerMappingRequest, UpdateControllerMappingResponse, UpdateEmulatorActionRequest, UpdateEmulatorActionResponse, UpdateEmulatorConfigurationRequest, UpdateEmulatorConfigurationResponse, UpdateEmulatorRequest, UpdateEmulatorResponse, UpdateHotkeyProfileBindingRequest, UpdateHotkeyProfileBindingResponse, UpdateHotkeyProfileRequest, UpdateHotkeyProfileResponse, UpdateSessionRequest, UpdateSessionResponse, UpdateShaderPresetRequest, UpdateShaderPresetResponse, UpdateToolActionRequest, UpdateToolActionResponse, UpdateToolOptionRequest, UpdateToolOptionResponse, UpdateToolReleaseRequest, UpdateToolReleaseResponse, UpdateToolRequest, UpdateToolResponse
from gamer_shared.core.services import Service
from gamer_shared.http.internal_transport import InternalTransport
from pydantic import TypeAdapter


class ArcadeClient:
    def __init__(self, transport: InternalTransport) -> None:
        self.transport = transport


    async def list_arcades(self, *, on_behalf_of: str | None = None) -> ListArcadesResponse:
        """``GET /api/arcades``: Stub for `GET /arcades`.

Client API: Show list of available arcades
        """

        response = await self.transport.get(Service.ARCADE_API, "/api/arcades", on_behalf_of=on_behalf_of)

        return ListArcadesResponse.model_validate(response.json())


    async def create_arcade_enrollment_code(self, body: CreateArcadeEnrollmentCodeRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateArcadeEnrollmentCodeResponse:
        """``POST /api/arcades/enrollment-codes``: Stub for `POST /arcades/enrollment-codes`.

Client API: Create a one-time enrollment code for a signed-in user, which the user gives to the Arcade Agent on a new machine
        """

        response = await self.transport.post(Service.ARCADE_API, "/api/arcades/enrollment-codes", json=TypeAdapter(CreateArcadeEnrollmentCodeRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateArcadeEnrollmentCodeResponse.model_validate(response.json())


    async def delete_arcade(self, arcade_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/arcades/{arcade_id}``: Stub for `DELETE /arcades/{arcade_id}`.

Client API: Delete an arcade
        """

        await self.transport.delete(Service.ARCADE_API, f"/api/arcades/{arcade_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def list_sessions(self, *, on_behalf_of: str | None = None) -> ListSessionsResponse:
        """``GET /api/sessions``: Stub for `GET /sessions`.

Client API: List the user's sessions
Client API: Filter the user's sessions by active or past, and by arcade
        """

        response = await self.transport.get(Service.ARCADE_API, "/api/sessions", on_behalf_of=on_behalf_of)

        return ListSessionsResponse.model_validate(response.json())


    async def create_session(self, body: CreateSessionRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateSessionResponse:
        """``POST /api/sessions``: Stub for `POST /sessions`.

Client API: Start session
Client API: Start a session with one launch game and any number of other games, each with the save slot chosen for it or none
Client API: Take the release chosen for each game of the session, and use the preferred or most recently added release of a game when the request names none
Client API: Pick the runner of a PC launch game from the game sources each runner handles, without a choice by the user
Client API: Refuse to start a session when the user does not have one of its games or the games are not all on one platform, by getting each game
Client API: Give the arcade only the bindings of the hotkey profile whose action the session's emulator or tools offer, each with the trigger of that action
Client API: Take the option values of each selected tool when a session starts
Client API: Launch a PC game with the executable path stored on its release, and fail the launch with an error when the release has none or the file is not there after installation
        """

        response = await self.transport.post(Service.ARCADE_API, "/api/sessions", json=TypeAdapter(CreateSessionRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateSessionResponse.model_validate(response.json())


    async def get_session(self, session_id: str, *, on_behalf_of: str | None = None) -> GetSessionResponse:
        """``GET /api/sessions/{session_id}``: Stub for `GET /sessions/{session_id}`.

Client API: Check session status, including recovering or removing a stale or failed session
Client API: Show save version result upon session end
Client API: Show Punktfunk connection details
Client API: Show what the session runs: its games with the launch game marked, their save slots, the emulator and its release, the tools with their option values, and the configurations
Client API: Show status of configuration change during session
Client API: Show status of additions to session
Client API: List the actions the session's emulator and tools offer, with the parameters of each
Client API: List the bindings of the session's hotkey profile that work in the session, which are those whose action the session's emulator or tools offer
Client API: Show the error and the end of the log when a command such as launch fails
        """

        response = await self.transport.get(Service.ARCADE_API, f"/api/sessions/{session_id}", on_behalf_of=on_behalf_of)

        return GetSessionResponse.model_validate(response.json())


    async def update_session(self, session_id: str, body: UpdateSessionRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateSessionResponse:
        """``PATCH /api/sessions/{session_id}``: Stub for `PATCH /sessions/{session_id}`.

Client API: Switch the controller mapping, hotkey profile or shader of a running session, through optional fields of the same request that adds games, save slots and tools
Client API: Add a game, a save slot for a game that has none, or a tool to a running session, through add-only fields, so nothing is removed from a session
Client API: Take the release chosen for an added game, and use the preferred or most recently added release when the request names none
Client API: Return the commands a change queued, so that the status of each can be shown
        """

        response = await self.transport.patch(Service.ARCADE_API, f"/api/sessions/{session_id}", json=TypeAdapter(UpdateSessionRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateSessionResponse.model_validate(response.json())


    async def stop_session(self, session_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> StopSessionResponse:
        """``POST /api/sessions/{session_id}/stop``: Stub for `POST /sessions/{session_id}/stop`.

Client API: End session
        """

        response = await self.transport.post(Service.ARCADE_API, f"/api/sessions/{session_id}/stop", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return StopSessionResponse.model_validate(response.json())


    async def list_session_actions(self, session_id: str, *, on_behalf_of: str | None = None) -> ListSessionActionsResponse:
        """``GET /api/sessions/{session_id}/actions``: Stub for `GET /sessions/{session_id}/actions`.

Client API: Show status of actions
        """

        response = await self.transport.get(Service.ARCADE_API, f"/api/sessions/{session_id}/actions", on_behalf_of=on_behalf_of)

        return ListSessionActionsResponse.model_validate(response.json())


    async def create_session_action(self, session_id: str, body: CreateSessionActionRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateSessionActionResponse:
        """``POST /api/sessions/{session_id}/actions``: Stub for `POST /sessions/{session_id}/actions`.

Client API: Initiate action
        """

        response = await self.transport.post(Service.ARCADE_API, f"/api/sessions/{session_id}/actions", json=TypeAdapter(CreateSessionActionRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateSessionActionResponse.model_validate(response.json())


    async def list_emulators(self, *, on_behalf_of: str | None = None) -> ListEmulatorsResponse:
        """``GET /api/emulators``: Stub for `GET /emulators`.

Client API: List emulators
Client API: List the runners that start PC games, such as Proton and Steam, with their releases. A runner is an emulator whose kind is runner, and the list can be filtered by kind
        """

        response = await self.transport.get(Service.ARCADE_API, "/api/emulators", on_behalf_of=on_behalf_of)

        return ListEmulatorsResponse.model_validate(response.json())


    async def list_emulator_configurations(self, *, on_behalf_of: str | None = None) -> ListEmulatorConfigurationsResponse:
        """``GET /api/emulators/configurations``: Stub for `GET /emulators/configurations`.

Client API: List emulator configurations for the emulator given in the query
        """

        response = await self.transport.get(Service.ARCADE_API, "/api/emulators/configurations", on_behalf_of=on_behalf_of)

        return ListEmulatorConfigurationsResponse.model_validate(response.json())


    async def create_emulator_configuration(self, body: CreateEmulatorConfigurationRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateEmulatorConfigurationResponse:
        """``POST /api/emulators/configurations``: Stub for `POST /emulators/configurations`.

Client API: Create new emulator configuration
        """

        response = await self.transport.post(Service.ARCADE_API, "/api/emulators/configurations", json=TypeAdapter(CreateEmulatorConfigurationRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateEmulatorConfigurationResponse.model_validate(response.json())


    async def get_emulator(self, emulator_id: str, *, on_behalf_of: str | None = None) -> GetEmulatorResponse:
        """``GET /api/emulators/{emulator_id}``: Stub for `GET /emulators/{emulator_id}`.

Client API: Get emulator details and releases
Client API: Show the platforms an emulator runs, with the core and whether the emulator is the default for each
Client API: List the actions an emulator offers during play, with the platforms each is limited to, whether it is shipped or added by the user, and whether it is a common action
Client API: List the fixed set of settings an emulator's definition offers, with the allowed values, the default and the releases of each
        """

        response = await self.transport.get(Service.ARCADE_API, f"/api/emulators/{emulator_id}", on_behalf_of=on_behalf_of)

        return GetEmulatorResponse.model_validate(response.json())


    async def update_emulator(self, emulator_id: str, body: UpdateEmulatorRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateEmulatorResponse:
        """``PATCH /api/emulators/{emulator_id}``: Stub for `PATCH /emulators/{emulator_id}`.

Client API: Set the default release of an emulator
        """

        response = await self.transport.patch(Service.ARCADE_API, f"/api/emulators/{emulator_id}", json=TypeAdapter(UpdateEmulatorRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateEmulatorResponse.model_validate(response.json())


    async def set_emulator_platform_default(self, platform: str, body: SetEmulatorPlatformDefaultRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SetEmulatorPlatformDefaultResponse:
        """``PUT /api/emulators/platforms/{platform}/default``: Stub for `PUT /emulators/platforms/{platform}/default`.

Client API: Make an emulator the default for a platform
        """

        response = await self.transport.put(Service.ARCADE_API, f"/api/emulators/platforms/{platform}/default", json=TypeAdapter(SetEmulatorPlatformDefaultRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return SetEmulatorPlatformDefaultResponse.model_validate(response.json())


    async def create_emulator_release(self, body: CreateEmulatorReleaseRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateEmulatorReleaseResponse:
        """``POST /api/emulators/releases``: Stub for `POST /emulators/releases`.

Client API: Add emulator release, which takes its launch command and action triggers from the shipped definition
        """

        response = await self.transport.post(Service.ARCADE_API, "/api/emulators/releases", json=TypeAdapter(CreateEmulatorReleaseRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateEmulatorReleaseResponse.model_validate(response.json())


    async def get_emulator_release(self, release_id: str, *, on_behalf_of: str | None = None) -> GetEmulatorReleaseResponse:
        """``GET /api/emulators/releases/{release_id}``: Stub for `GET /emulators/releases/{release_id}`.

Client API: Show a release with its packages and the launch command that is run for it
        """

        response = await self.transport.get(Service.ARCADE_API, f"/api/emulators/releases/{release_id}", on_behalf_of=on_behalf_of)

        return GetEmulatorReleaseResponse.model_validate(response.json())


    async def delete_emulator_release(self, release_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/emulators/releases/{release_id}``: Stub for `DELETE /emulators/releases/{release_id}`.

Client API: Delete emulator release
        """

        await self.transport.delete(Service.ARCADE_API, f"/api/emulators/releases/{release_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def create_emulator_package(self, body: CreateEmulatorPackageRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateEmulatorPackageResponse:
        """``POST /api/emulators/packages``: Stub for `POST /emulators/packages`.

Client API: Add a package for one operating system and CPU, with its executable path and whether it is unpacked
        """

        response = await self.transport.post(Service.ARCADE_API, "/api/emulators/packages", json=TypeAdapter(CreateEmulatorPackageRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateEmulatorPackageResponse.model_validate(response.json())


    async def delete_emulator_package(self, package_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/emulators/packages/{package_id}``: Stub for `DELETE /emulators/packages/{package_id}`.

Client API: Remove a package from a release
        """

        await self.transport.delete(Service.ARCADE_API, f"/api/emulators/packages/{package_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def create_emulator_action(self, body: CreateEmulatorActionRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateEmulatorActionResponse:
        """``POST /api/emulators/actions``: Stub for `POST /emulators/actions`.

Client API: Add an action to an emulator as a key press with modifiers or a command
Client API: Reject an action whose name a shipped action uses, or whose key a shipped action trigger uses
        """

        response = await self.transport.post(Service.ARCADE_API, "/api/emulators/actions", json=TypeAdapter(CreateEmulatorActionRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateEmulatorActionResponse.model_validate(response.json())


    async def update_emulator_action(self, action_id: str, body: UpdateEmulatorActionRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateEmulatorActionResponse:
        """``PATCH /api/emulators/actions/{action_id}``: Stub for `PATCH /emulators/actions/{action_id}`.

Client API: Modify an action the user added to an emulator
        """

        response = await self.transport.patch(Service.ARCADE_API, f"/api/emulators/actions/{action_id}", json=TypeAdapter(UpdateEmulatorActionRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateEmulatorActionResponse.model_validate(response.json())


    async def delete_emulator_action(self, action_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/emulators/actions/{action_id}``: Stub for `DELETE /emulators/actions/{action_id}`.

Client API: Delete an action the user added to an emulator
Client API: Remove the hotkey bindings of an action when the action is deleted
        """

        await self.transport.delete(Service.ARCADE_API, f"/api/emulators/actions/{action_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def get_emulator_configuration(self, configuration_id: str, *, on_behalf_of: str | None = None) -> GetEmulatorConfigurationResponse:
        """``GET /api/emulators/configurations/{configuration_id}``: Stub for `GET /emulators/configurations/{configuration_id}`.

Client API: Show emulator configuration details
        """

        response = await self.transport.get(Service.ARCADE_API, f"/api/emulators/configurations/{configuration_id}", on_behalf_of=on_behalf_of)

        return GetEmulatorConfigurationResponse.model_validate(response.json())


    async def update_emulator_configuration(self, configuration_id: str, body: UpdateEmulatorConfigurationRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateEmulatorConfigurationResponse:
        """``PATCH /api/emulators/configurations/{configuration_id}``: Stub for `PATCH /emulators/configurations/{configuration_id}`.

Client API: Modify emulator configuration
        """

        response = await self.transport.patch(Service.ARCADE_API, f"/api/emulators/configurations/{configuration_id}", json=TypeAdapter(UpdateEmulatorConfigurationRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateEmulatorConfigurationResponse.model_validate(response.json())


    async def delete_emulator_configuration(self, configuration_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/emulators/configurations/{configuration_id}``: Stub for `DELETE /emulators/configurations/{configuration_id}`.

Client API: Delete emulator configuration
        """

        await self.transport.delete(Service.ARCADE_API, f"/api/emulators/configurations/{configuration_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def list_firmware(self, *, on_behalf_of: str | None = None) -> ListFirmwareResponse:
        """``GET /api/firmware``: Stub for `GET /firmware`.

Client API: List required and added firmware files
        """

        response = await self.transport.get(Service.ARCADE_API, "/api/firmware", on_behalf_of=on_behalf_of)

        return ListFirmwareResponse.model_validate(response.json())


    async def create_firmware(self, body: CreateFirmwareRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateFirmwareResponse:
        """``POST /api/firmware``: Stub for `POST /firmware`.

Client API: Add firmware file
        """

        response = await self.transport.post(Service.ARCADE_API, "/api/firmware", json=TypeAdapter(CreateFirmwareRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateFirmwareResponse.model_validate(response.json())


    async def delete_firmware(self, firmware_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/firmware/{firmware_id}``: Stub for `DELETE /firmware/{firmware_id}`.

Client API: Delete firmware file
        """

        await self.transport.delete(Service.ARCADE_API, f"/api/firmware/{firmware_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def list_tools(self, *, on_behalf_of: str | None = None) -> ListToolsResponse:
        """``GET /api/tools``: Stub for `GET /tools`.

Client API: List tools
Client API: Mark which tools are shipped and which the user created
        """

        response = await self.transport.get(Service.ARCADE_API, "/api/tools", on_behalf_of=on_behalf_of)

        return ListToolsResponse.model_validate(response.json())


    async def create_tool(self, body: CreateToolRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateToolResponse:
        """``POST /api/tools``: Stub for `POST /tools`.

Client API: Add tools
        """

        response = await self.transport.post(Service.ARCADE_API, "/api/tools", json=TypeAdapter(CreateToolRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateToolResponse.model_validate(response.json())


    async def get_tool(self, tool_id: str, *, on_behalf_of: str | None = None) -> GetToolResponse:
        """``GET /api/tools/{tool_id}``: Stub for `GET /tools/{tool_id}`.

Client API: Show tool details and releases
Client API: Show whether a tool is shipped, and so cannot be changed
Client API: List the options of a tool, and which of them no release's launch command uses
Client API: List the actions of a tool, each as a key press or a command
        """

        response = await self.transport.get(Service.ARCADE_API, f"/api/tools/{tool_id}", on_behalf_of=on_behalf_of)

        return GetToolResponse.model_validate(response.json())


    async def update_tool(self, tool_id: str, body: UpdateToolRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateToolResponse:
        """``PATCH /api/tools/{tool_id}``: Stub for `PATCH /tools/{tool_id}`.

Client API: Modify tool settings
Client API: Set when a tool runs: before launch, around the emulator, alongside it, or loaded by the emulator
Client API: Set the operating systems, platforms, emulators and runners a tool works with
Client API: Set the default release of a tool
        """

        response = await self.transport.patch(Service.ARCADE_API, f"/api/tools/{tool_id}", json=TypeAdapter(UpdateToolRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateToolResponse.model_validate(response.json())


    async def delete_tool(self, tool_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/tools/{tool_id}``: Stub for `DELETE /tools/{tool_id}`.

Client API: Delete tools
        """

        await self.transport.delete(Service.ARCADE_API, f"/api/tools/{tool_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def create_tool_release(self, body: CreateToolReleaseRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateToolReleaseResponse:
        """``POST /api/tools/releases``: Stub for `POST /tools/releases`.

Client API: Add tool release
        """

        response = await self.transport.post(Service.ARCADE_API, "/api/tools/releases", json=TypeAdapter(CreateToolReleaseRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateToolReleaseResponse.model_validate(response.json())


    async def get_tool_release(self, release_id: str, *, on_behalf_of: str | None = None) -> GetToolReleaseResponse:
        """``GET /api/tools/releases/{release_id}``: Stub for `GET /tools/releases/{release_id}`.

Client API: List the tool's options as placeholders for the launch command
Client API: Show a release with its packages, launch command and file placements
        """

        response = await self.transport.get(Service.ARCADE_API, f"/api/tools/releases/{release_id}", on_behalf_of=on_behalf_of)

        return GetToolReleaseResponse.model_validate(response.json())


    async def update_tool_release(self, release_id: str, body: UpdateToolReleaseRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateToolReleaseResponse:
        """``PATCH /api/tools/releases/{release_id}``: Stub for `PATCH /tools/releases/{release_id}`.

Client API: Set the launch arguments and environment variables of a release of a tool the user created, for every package or for one
Client API: Set the files a release of a tool the user created places inside the emulator's folders, for a tool the emulator loads
        """

        response = await self.transport.patch(Service.ARCADE_API, f"/api/tools/releases/{release_id}", json=TypeAdapter(UpdateToolReleaseRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateToolReleaseResponse.model_validate(response.json())


    async def delete_tool_release(self, release_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/tools/releases/{release_id}``: Stub for `DELETE /tools/releases/{release_id}`.

Client API: Delete tool release
        """

        await self.transport.delete(Service.ARCADE_API, f"/api/tools/releases/{release_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def create_tool_package(self, body: CreateToolPackageRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateToolPackageResponse:
        """``POST /api/tools/packages``: Stub for `POST /tools/packages`.

Client API: Add a package for one operating system and CPU, with its executable path and whether it is unpacked
        """

        response = await self.transport.post(Service.ARCADE_API, "/api/tools/packages", json=TypeAdapter(CreateToolPackageRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateToolPackageResponse.model_validate(response.json())


    async def delete_tool_package(self, package_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/tools/packages/{package_id}``: Stub for `DELETE /tools/packages/{package_id}`.

Client API: Remove a package from a release
        """

        await self.transport.delete(Service.ARCADE_API, f"/api/tools/packages/{package_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def create_tool_action(self, body: CreateToolActionRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateToolActionResponse:
        """``POST /api/tools/actions``: Stub for `POST /tools/actions`.

Client API: Add an action to a tool the user created, as a key press with modifiers and a target window, or a command with parameters
Client API: Reject an action whose name the tool already uses
        """

        response = await self.transport.post(Service.ARCADE_API, "/api/tools/actions", json=TypeAdapter(CreateToolActionRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateToolActionResponse.model_validate(response.json())


    async def update_tool_action(self, action_id: str, body: UpdateToolActionRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateToolActionResponse:
        """``PATCH /api/tools/actions/{action_id}``: Stub for `PATCH /tools/actions/{action_id}`.

Client API: Modify an action of a tool the user created
        """

        response = await self.transport.patch(Service.ARCADE_API, f"/api/tools/actions/{action_id}", json=TypeAdapter(UpdateToolActionRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateToolActionResponse.model_validate(response.json())


    async def delete_tool_action(self, action_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/tools/actions/{action_id}``: Stub for `DELETE /tools/actions/{action_id}`.

Client API: Delete an action of a tool the user created
Client API: Remove the hotkey bindings of an action when the action is deleted
        """

        await self.transport.delete(Service.ARCADE_API, f"/api/tools/actions/{action_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def create_tool_option(self, body: CreateToolOptionRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateToolOptionResponse:
        """``POST /api/tools/options``: Stub for `POST /tools/options`.

Client API: Add an option to a tool the user created: a name, a type of on/off, number, text or choice, the choices and a default
        """

        response = await self.transport.post(Service.ARCADE_API, "/api/tools/options", json=TypeAdapter(CreateToolOptionRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateToolOptionResponse.model_validate(response.json())


    async def update_tool_option(self, option_id: str, body: UpdateToolOptionRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateToolOptionResponse:
        """``PATCH /api/tools/options/{option_id}``: Stub for `PATCH /tools/options/{option_id}`.

Client API: Modify an option of a tool the user created
        """

        response = await self.transport.patch(Service.ARCADE_API, f"/api/tools/options/{option_id}", json=TypeAdapter(UpdateToolOptionRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateToolOptionResponse.model_validate(response.json())


    async def delete_tool_option(self, option_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/tools/options/{option_id}``: Stub for `DELETE /tools/options/{option_id}`.

Client API: Delete an option of a tool the user created
        """

        await self.transport.delete(Service.ARCADE_API, f"/api/tools/options/{option_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def list_controller_mappings(self, *, on_behalf_of: str | None = None) -> ListControllerMappingsResponse:
        """``GET /api/controller-mappings``: Stub for `GET /controller-mappings`.

Client API: List controller mappings
        """

        response = await self.transport.get(Service.ARCADE_API, "/api/controller-mappings", on_behalf_of=on_behalf_of)

        return ListControllerMappingsResponse.model_validate(response.json())


    async def create_controller_mapping(self, body: CreateControllerMappingRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateControllerMappingResponse:
        """``POST /api/controller-mappings``: Stub for `POST /controller-mappings`.

Client API: Create new controller mapping
        """

        response = await self.transport.post(Service.ARCADE_API, "/api/controller-mappings", json=TypeAdapter(CreateControllerMappingRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateControllerMappingResponse.model_validate(response.json())


    async def list_controller_mapping_controls(self, *, on_behalf_of: str | None = None) -> ListControllerMappingControlsResponse:
        """``GET /api/controller-mappings/controls``: Stub for `GET /controller-mappings/controls`.

Client API: List available controls for controller mappings, for the emulator and platform given in the query
        """

        response = await self.transport.get(Service.ARCADE_API, "/api/controller-mappings/controls", on_behalf_of=on_behalf_of)

        return ListControllerMappingControlsResponse.model_validate(response.json())


    async def get_controller_mapping(self, mapping_id: str, *, on_behalf_of: str | None = None) -> GetControllerMappingResponse:
        """``GET /api/controller-mappings/{mapping_id}``: Stub for `GET /controller-mappings/{mapping_id}`.

Client API: Show controller mapping details
        """

        response = await self.transport.get(Service.ARCADE_API, f"/api/controller-mappings/{mapping_id}", on_behalf_of=on_behalf_of)

        return GetControllerMappingResponse.model_validate(response.json())


    async def update_controller_mapping(self, mapping_id: str, body: UpdateControllerMappingRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateControllerMappingResponse:
        """``PATCH /api/controller-mappings/{mapping_id}``: Stub for `PATCH /controller-mappings/{mapping_id}`.

Client API: Modify controller mapping
        """

        response = await self.transport.patch(Service.ARCADE_API, f"/api/controller-mappings/{mapping_id}", json=TypeAdapter(UpdateControllerMappingRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateControllerMappingResponse.model_validate(response.json())


    async def delete_controller_mapping(self, mapping_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/controller-mappings/{mapping_id}``: Stub for `DELETE /controller-mappings/{mapping_id}`.

Client API: Delete controller mapping
        """

        await self.transport.delete(Service.ARCADE_API, f"/api/controller-mappings/{mapping_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def list_hotkey_profiles(self, *, on_behalf_of: str | None = None) -> ListHotkeyProfilesResponse:
        """``GET /api/hotkey-profiles``: Stub for `GET /hotkey-profiles`.

Client API: List hotkey profiles
        """

        response = await self.transport.get(Service.ARCADE_API, "/api/hotkey-profiles", on_behalf_of=on_behalf_of)

        return ListHotkeyProfilesResponse.model_validate(response.json())


    async def create_hotkey_profile(self, body: CreateHotkeyProfileRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateHotkeyProfileResponse:
        """``POST /api/hotkey-profiles``: Stub for `POST /hotkey-profiles`.

Client API: Create new hotkey profile for a controller or a keyboard, which starts with Gamer's default bindings
        """

        response = await self.transport.post(Service.ARCADE_API, "/api/hotkey-profiles", json=TypeAdapter(CreateHotkeyProfileRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateHotkeyProfileResponse.model_validate(response.json())


    async def list_hotkey_profile_actions(self, *, on_behalf_of: str | None = None) -> ListHotkeyProfileActionsResponse:
        """``GET /api/hotkey-profiles/actions``: Stub for `GET /hotkey-profiles/actions`.

Client API: List the actions a hotkey can be bound to: Gamer's actions, the common emulator actions with the emulators that support each, and the specific actions of each emulator and tool
        """

        response = await self.transport.get(Service.ARCADE_API, "/api/hotkey-profiles/actions", on_behalf_of=on_behalf_of)

        return ListHotkeyProfileActionsResponse.model_validate(response.json())


    async def create_hotkey_profile_binding(self, body: CreateHotkeyProfileBindingRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateHotkeyProfileBindingResponse:
        """``POST /api/hotkey-profiles/bindings``: Stub for `POST /hotkey-profiles/bindings`.

Client API: Add a binding to a hotkey profile, in one of three groups: Gamer actions, common emulator actions, and actions of one emulator or tool
Client API: Reject a new binding whose combination another binding of the hotkey profile has, and name the binding that has it
        """

        response = await self.transport.post(Service.ARCADE_API, "/api/hotkey-profiles/bindings", json=TypeAdapter(CreateHotkeyProfileBindingRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateHotkeyProfileBindingResponse.model_validate(response.json())


    async def update_hotkey_profile_binding(self, binding_id: str, body: UpdateHotkeyProfileBindingRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateHotkeyProfileBindingResponse:
        """``PATCH /api/hotkey-profiles/bindings/{binding_id}``: Stub for `PATCH /hotkey-profiles/bindings/{binding_id}`.

Client API: Change the combination or the action of a binding of a hotkey profile
Client API: Reject a change that gives two bindings of a hotkey profile the same combination, and name the binding that has it
        """

        response = await self.transport.patch(Service.ARCADE_API, f"/api/hotkey-profiles/bindings/{binding_id}", json=TypeAdapter(UpdateHotkeyProfileBindingRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateHotkeyProfileBindingResponse.model_validate(response.json())


    async def delete_hotkey_profile_binding(self, binding_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/hotkey-profiles/bindings/{binding_id}``: Stub for `DELETE /hotkey-profiles/bindings/{binding_id}`.

Client API: Remove a binding from a hotkey profile
        """

        await self.transport.delete(Service.ARCADE_API, f"/api/hotkey-profiles/bindings/{binding_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def get_hotkey_profile(self, profile_id: str, *, on_behalf_of: str | None = None) -> GetHotkeyProfileResponse:
        """``GET /api/hotkey-profiles/{profile_id}``: Stub for `GET /hotkey-profiles/{profile_id}`.

Client API: Show hotkey profile details
        """

        response = await self.transport.get(Service.ARCADE_API, f"/api/hotkey-profiles/{profile_id}", on_behalf_of=on_behalf_of)

        return GetHotkeyProfileResponse.model_validate(response.json())


    async def update_hotkey_profile(self, profile_id: str, body: UpdateHotkeyProfileRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateHotkeyProfileResponse:
        """``PATCH /api/hotkey-profiles/{profile_id}``: Stub for `PATCH /hotkey-profiles/{profile_id}`.

Client API: Modify hotkey profile
        """

        response = await self.transport.patch(Service.ARCADE_API, f"/api/hotkey-profiles/{profile_id}", json=TypeAdapter(UpdateHotkeyProfileRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateHotkeyProfileResponse.model_validate(response.json())


    async def delete_hotkey_profile(self, profile_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/hotkey-profiles/{profile_id}``: Stub for `DELETE /hotkey-profiles/{profile_id}`.

Client API: Delete hotkey profile
        """

        await self.transport.delete(Service.ARCADE_API, f"/api/hotkey-profiles/{profile_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def list_shaders(self, *, on_behalf_of: str | None = None) -> ListShadersResponse:
        """``GET /api/shaders``: Stub for `GET /shaders`.

Client API: List the shaders Gamer ships, which are tested on the Gamer image, each with a short description
        """

        response = await self.transport.get(Service.ARCADE_API, "/api/shaders", on_behalf_of=on_behalf_of)

        return ListShadersResponse.model_validate(response.json())


    async def list_shader_presets(self, *, on_behalf_of: str | None = None) -> ListShaderPresetsResponse:
        """``GET /api/shaders/presets``: Stub for `GET /shaders/presets`.

Client API: List the user's shader presets
        """

        response = await self.transport.get(Service.ARCADE_API, "/api/shaders/presets", on_behalf_of=on_behalf_of)

        return ListShaderPresetsResponse.model_validate(response.json())


    async def create_shader_preset(self, body: CreateShaderPresetRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateShaderPresetResponse:
        """``POST /api/shaders/presets``: Stub for `POST /shaders/presets`.

Client API: Create a shader preset from the shipped shader named in the request, with the parameter values the user changed
Client API: Reject a shader preset with a parameter the shader does not have or a value outside the parameter's range
        """

        response = await self.transport.post(Service.ARCADE_API, "/api/shaders/presets", json=TypeAdapter(CreateShaderPresetRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateShaderPresetResponse.model_validate(response.json())


    async def get_shader_preset(self, preset_id: str, *, on_behalf_of: str | None = None) -> GetShaderPresetResponse:
        """``GET /api/shaders/presets/{preset_id}``: Stub for `GET /shaders/presets/{preset_id}`.

Client API: Show shader preset details
        """

        response = await self.transport.get(Service.ARCADE_API, f"/api/shaders/presets/{preset_id}", on_behalf_of=on_behalf_of)

        return GetShaderPresetResponse.model_validate(response.json())


    async def update_shader_preset(self, preset_id: str, body: UpdateShaderPresetRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> UpdateShaderPresetResponse:
        """``PATCH /api/shaders/presets/{preset_id}``: Stub for `PATCH /shaders/presets/{preset_id}`.

Client API: Modify shader preset
        """

        response = await self.transport.patch(Service.ARCADE_API, f"/api/shaders/presets/{preset_id}", json=TypeAdapter(UpdateShaderPresetRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return UpdateShaderPresetResponse.model_validate(response.json())


    async def delete_shader_preset(self, preset_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/shaders/presets/{preset_id}``: Stub for `DELETE /shaders/presets/{preset_id}`.

Client API: Delete shader preset
        """

        await self.transport.delete(Service.ARCADE_API, f"/api/shaders/presets/{preset_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def get_shader(self, shader_id: str, *, on_behalf_of: str | None = None) -> GetShaderResponse:
        """``GET /api/shaders/{shader_id}``: Stub for `GET /shaders/{shader_id}`.

Client API: Show the parameters of a shipped shader, each with its range, step and default
        """

        response = await self.transport.get(Service.ARCADE_API, f"/api/shaders/{shader_id}", on_behalf_of=on_behalf_of)

        return GetShaderResponse.model_validate(response.json())
