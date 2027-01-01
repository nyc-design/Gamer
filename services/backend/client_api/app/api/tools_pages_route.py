"""Tools Pages Route of the Client API: Serves the Workshop Page, the Tool Details Page, the Tool Release Modal, the Option Modal and the Action Modal. Each page or modal has one endpoint that loads what it shows, and the others are its actions.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException

from app.models.contracts.tools_pages_contracts import (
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

router = APIRouter(prefix="/api", tags=["tools-pages-route"])


# STUB: list_tools
@router.get("/tools")
async def list_tools() -> ListToolsResponse:
    """Stub for `GET /tools`.

    Workshop Page: List available tools
    Workshop Page: Mark which tools Gamer ships and which the user created
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_tool
@router.post("/tools")
async def create_tool(body: CreateToolRequest) -> CreateToolResponse:
    """Stub for `POST /tools`.

    Workshop Page: Create new tool
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_tool
@router.get("/tools/{tool_id}")
async def get_tool(tool_id: str) -> GetToolResponse:
    """Stub for `GET /tools/{tool_id}`.

    Tool Details Page: Show tool details and releases
    Tool Details Page: Show a tool Gamer ships as read-only, because only a tool the user created can be changed
    Tool Details Page: List the options of the tool, which are the values the user chooses for the tool in the Session Builder
    Tool Details Page: Warn about an option that no release's launch command uses
    Tool Details Page: List the actions of the tool, each as a key press or a command
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_tool
@router.patch("/tools/{tool_id}")
async def update_tool(tool_id: str, body: UpdateToolRequest) -> UpdateToolResponse:
    """Stub for `PATCH /tools/{tool_id}`.

    Tool Details Page: Modify tool settings
    Tool Details Page: Set when the tool runs: before launch, around the emulator, alongside it, or loaded by the emulator
    Tool Details Page: Set the operating systems, platforms, emulators and runners the tool works with
    Tool Details Page: Set the default release of the tool
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_tool
@router.delete("/tools/{tool_id}", status_code=204)
async def delete_tool(tool_id: str) -> None:
    """Stub for `DELETE /tools/{tool_id}`.

    Tool Details Page: Delete tool
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_tool_release
@router.post("/tools/releases")
async def create_tool_release(
    body: CreateToolReleaseRequest,
) -> CreateToolReleaseResponse:
    """Stub for `POST /tools/releases`.

    Tool Release Modal: Add a release, which for a shipped tool takes its launch command and file placements from Gamer's definition
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_tool_release
@router.get("/tools/releases/{release_id}")
async def get_tool_release(release_id: str) -> GetToolReleaseResponse:
    """Stub for `GET /tools/releases/{release_id}`.

    Tool Release Modal: Show a release with its packages for each operating system and CPU
    Tool Release Modal: Show the launch command of a release and the placeholders it can use
    Tool Release Modal: List the tool's options as placeholders for the launch command
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_tool_release
@router.patch("/tools/releases/{release_id}")
async def update_tool_release(
    release_id: str, body: UpdateToolReleaseRequest
) -> UpdateToolReleaseResponse:
    """Stub for `PATCH /tools/releases/{release_id}`.

    Tool Release Modal: Set the launch arguments and environment variables of a release of a tool the user created, for every package or for one
    Tool Release Modal: Set the files a release of a tool the user created places inside the emulator's folders, for a tool the emulator loads
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_tool_release
@router.delete("/tools/releases/{release_id}", status_code=204)
async def delete_tool_release(release_id: str) -> None:
    """Stub for `DELETE /tools/releases/{release_id}`.

    Tool Details Page: Delete tool release
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_tool_package
@router.post("/tools/packages")
async def create_tool_package(
    body: CreateToolPackageRequest,
) -> CreateToolPackageResponse:
    """Stub for `POST /tools/packages`.

    Tool Release Modal: Add a package for one operating system and CPU, with its executable path and whether it is unpacked
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_tool_package
@router.delete("/tools/packages/{package_id}", status_code=204)
async def delete_tool_package(package_id: str) -> None:
    """Stub for `DELETE /tools/packages/{package_id}`.

    Tool Release Modal: Remove a package
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_tool_action
@router.post("/tools/actions")
async def create_tool_action(body: CreateToolActionRequest) -> CreateToolActionResponse:
    """Stub for `POST /tools/actions`.

    Action Modal: Add an action to a tool the user created, as a key press with modifiers or a command with parameters
    Action Modal: Choose the window a tool's key press goes to, the emulator's or the tool's own
    Action Modal: Reject an action whose name the tool already uses
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_tool_action
@router.patch("/tools/actions/{action_id}")
async def update_tool_action(
    action_id: str, body: UpdateToolActionRequest
) -> UpdateToolActionResponse:
    """Stub for `PATCH /tools/actions/{action_id}`.

    Action Modal: Modify an action of a tool the user created
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_tool_action
@router.delete("/tools/actions/{action_id}", status_code=204)
async def delete_tool_action(action_id: str) -> None:
    """Stub for `DELETE /tools/actions/{action_id}`.

    Tool Details Page: Delete an action of a tool the user created
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_tool_option
@router.post("/tools/options")
async def create_tool_option(body: CreateToolOptionRequest) -> CreateToolOptionResponse:
    """Stub for `POST /tools/options`.

    Option Modal: Add an option to a tool the user created: a name, a type of on/off, number, text or choice, the choices and a default
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_tool_option
@router.patch("/tools/options/{option_id}")
async def update_tool_option(
    option_id: str, body: UpdateToolOptionRequest
) -> UpdateToolOptionResponse:
    """Stub for `PATCH /tools/options/{option_id}`.

    Option Modal: Modify an option of a tool the user created
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_tool_option
@router.delete("/tools/options/{option_id}", status_code=204)
async def delete_tool_option(option_id: str) -> None:
    """Stub for `DELETE /tools/options/{option_id}`.

    Tool Details Page: Delete an option of a tool the user created
    """
    raise HTTPException(status_code=501, detail="Not implemented")
