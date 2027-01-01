"""Tools Route of the Arcade API: Tools that run next to the emulator in a session, with their releases, packages, actions and options.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.contracts.arcade_contracts.tools_contracts import (
    CreateToolActionRequest,
    CreateToolActionResponse,
    CreateToolOptionRequest,
    CreateToolOptionResponse,
    CreateToolPackageRequest,
    CreateToolPackageResponse,
    CreateToolReleaseRequest,
    CreateToolReleaseResponse,
    CreateToolRequest,
    CreateToolResponse,
    GetToolReleaseResponse,
    GetToolResponse,
    ListToolsResponse,
    UpdateToolActionRequest,
    UpdateToolActionResponse,
    UpdateToolOptionRequest,
    UpdateToolOptionResponse,
    UpdateToolReleaseRequest,
    UpdateToolReleaseResponse,
    UpdateToolRequest,
    UpdateToolResponse,
)

router = APIRouter(prefix="/api", tags=["tools-route"])


# STUB: list_tools
@router.get("/tools")
async def list_tools() -> ListToolsResponse:
    """Stub for `GET /tools`.

    Client API: List tools
    Client API: Mark which tools are shipped and which the user created
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_tool
@router.post("/tools")
async def create_tool(body: CreateToolRequest) -> CreateToolResponse:
    """Stub for `POST /tools`.

    Client API: Add tools
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_tool
@router.get("/tools/{tool_id}")
async def get_tool(tool_id: str) -> GetToolResponse:
    """Stub for `GET /tools/{tool_id}`.

    Client API: Show tool details and releases
    Client API: Show whether a tool is shipped, and so cannot be changed
    Client API: List the options of a tool, and which of them no release's launch command uses
    Client API: List the actions of a tool, each as a key press or a command
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_tool
@router.patch("/tools/{tool_id}")
async def update_tool(tool_id: str, body: UpdateToolRequest) -> UpdateToolResponse:
    """Stub for `PATCH /tools/{tool_id}`.

    Client API: Modify tool settings
    Client API: Set when a tool runs: before launch, around the emulator, alongside it, or loaded by the emulator
    Client API: Set the operating systems, platforms, emulators and runners a tool works with
    Client API: Set the default release of a tool
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_tool
@router.delete("/tools/{tool_id}", status_code=204)
async def delete_tool(tool_id: str) -> None:
    """Stub for `DELETE /tools/{tool_id}`.

    Client API: Delete tools
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_tool_release
@router.post("/tools/releases")
async def create_tool_release(
    body: CreateToolReleaseRequest,
) -> CreateToolReleaseResponse:
    """Stub for `POST /tools/releases`.

    Client API: Add tool release
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_tool_release
@router.get("/tools/releases/{release_id}")
async def get_tool_release(release_id: str) -> GetToolReleaseResponse:
    """Stub for `GET /tools/releases/{release_id}`.

    Client API: List the tool's options as placeholders for the launch command
    Client API: Show a release with its packages, launch command and file placements
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_tool_release
@router.patch("/tools/releases/{release_id}")
async def update_tool_release(
    release_id: str, body: UpdateToolReleaseRequest
) -> UpdateToolReleaseResponse:
    """Stub for `PATCH /tools/releases/{release_id}`.

    Client API: Set the launch arguments and environment variables of a release of a tool the user created, for every package or for one
    Client API: Set the files a release of a tool the user created places inside the emulator's folders, for a tool the emulator loads
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_tool_release
@router.delete("/tools/releases/{release_id}", status_code=204)
async def delete_tool_release(release_id: str) -> None:
    """Stub for `DELETE /tools/releases/{release_id}`.

    Client API: Delete tool release
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_tool_package
@router.post("/tools/packages")
async def create_tool_package(
    body: CreateToolPackageRequest,
) -> CreateToolPackageResponse:
    """Stub for `POST /tools/packages`.

    Client API: Add a package for one operating system and CPU, with its executable path and whether it is unpacked
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_tool_package
@router.delete("/tools/packages/{package_id}", status_code=204)
async def delete_tool_package(package_id: str) -> None:
    """Stub for `DELETE /tools/packages/{package_id}`.

    Client API: Remove a package from a release
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_tool_action
@router.post("/tools/actions")
async def create_tool_action(body: CreateToolActionRequest) -> CreateToolActionResponse:
    """Stub for `POST /tools/actions`.

    Client API: Add an action to a tool the user created, as a key press with modifiers and a target window, or a command with parameters
    Client API: Reject an action whose name the tool already uses
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_tool_action
@router.patch("/tools/actions/{action_id}")
async def update_tool_action(
    action_id: str, body: UpdateToolActionRequest
) -> UpdateToolActionResponse:
    """Stub for `PATCH /tools/actions/{action_id}`.

    Client API: Modify an action of a tool the user created
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_tool_action
@router.delete("/tools/actions/{action_id}", status_code=204)
async def delete_tool_action(action_id: str) -> None:
    """Stub for `DELETE /tools/actions/{action_id}`.

    Client API: Delete an action of a tool the user created
    Client API: Remove the hotkey bindings of an action when the action is deleted
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_tool_option
@router.post("/tools/options")
async def create_tool_option(body: CreateToolOptionRequest) -> CreateToolOptionResponse:
    """Stub for `POST /tools/options`.

    Client API: Add an option to a tool the user created: a name, a type of on/off, number, text or choice, the choices and a default
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_tool_option
@router.patch("/tools/options/{option_id}")
async def update_tool_option(
    option_id: str, body: UpdateToolOptionRequest
) -> UpdateToolOptionResponse:
    """Stub for `PATCH /tools/options/{option_id}`.

    Client API: Modify an option of a tool the user created
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_tool_option
@router.delete("/tools/options/{option_id}", status_code=204)
async def delete_tool_option(option_id: str) -> None:
    """Stub for `DELETE /tools/options/{option_id}`.

    Client API: Delete an option of a tool the user created
    """
    raise HTTPException(status_code=501, detail="Not implemented")
