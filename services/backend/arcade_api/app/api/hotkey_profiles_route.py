"""Hotkey Profiles Route of the Arcade API: Hotkey profiles with their bindings, and the actions a binding can use: Gamer's own, the common emulator actions and the actions of one emulator or tool.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.contracts.arcade_contracts.hotkey_profiles_contracts import (
    CreateHotkeyProfileBindingRequest,
    CreateHotkeyProfileBindingResponse,
    CreateHotkeyProfileRequest,
    CreateHotkeyProfileResponse,
    GetHotkeyProfileResponse,
    ListHotkeyProfileActionsResponse,
    ListHotkeyProfilesResponse,
    UpdateHotkeyProfileBindingRequest,
    UpdateHotkeyProfileBindingResponse,
    UpdateHotkeyProfileRequest,
    UpdateHotkeyProfileResponse,
)

router = APIRouter(prefix="/api", tags=["hotkey-profiles-route"])


# STUB: list_hotkey_profiles
@router.get("/hotkey-profiles")
async def list_hotkey_profiles() -> ListHotkeyProfilesResponse:
    """Stub for `GET /hotkey-profiles`.

    Client API: List hotkey profiles
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_hotkey_profile
@router.post("/hotkey-profiles")
async def create_hotkey_profile(
    body: CreateHotkeyProfileRequest,
) -> CreateHotkeyProfileResponse:
    """Stub for `POST /hotkey-profiles`.

    Client API: Create new hotkey profile for a controller or a keyboard, which starts with Gamer's default bindings
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_hotkey_profile_actions
@router.get("/hotkey-profiles/actions")
async def list_hotkey_profile_actions() -> ListHotkeyProfileActionsResponse:
    """Stub for `GET /hotkey-profiles/actions`.

    Client API: List the actions a hotkey can be bound to: Gamer's actions, the common emulator actions with the emulators that support each, and the specific actions of each emulator and tool
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_hotkey_profile_binding
@router.post("/hotkey-profiles/bindings")
async def create_hotkey_profile_binding(
    body: CreateHotkeyProfileBindingRequest,
) -> CreateHotkeyProfileBindingResponse:
    """Stub for `POST /hotkey-profiles/bindings`.

    Client API: Add a binding to a hotkey profile, in one of three groups: Gamer actions, common emulator actions, and actions of one emulator or tool
    Client API: Reject a new binding whose combination another binding of the hotkey profile has, and name the binding that has it
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_hotkey_profile_binding
@router.patch("/hotkey-profiles/bindings/{binding_id}")
async def update_hotkey_profile_binding(
    binding_id: str, body: UpdateHotkeyProfileBindingRequest
) -> UpdateHotkeyProfileBindingResponse:
    """Stub for `PATCH /hotkey-profiles/bindings/{binding_id}`.

    Client API: Change the combination or the action of a binding of a hotkey profile
    Client API: Reject a change that gives two bindings of a hotkey profile the same combination, and name the binding that has it
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_hotkey_profile_binding
@router.delete("/hotkey-profiles/bindings/{binding_id}", status_code=204)
async def delete_hotkey_profile_binding(binding_id: str) -> None:
    """Stub for `DELETE /hotkey-profiles/bindings/{binding_id}`.

    Client API: Remove a binding from a hotkey profile
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_hotkey_profile
@router.get("/hotkey-profiles/{profile_id}")
async def get_hotkey_profile(profile_id: str) -> GetHotkeyProfileResponse:
    """Stub for `GET /hotkey-profiles/{profile_id}`.

    Client API: Show hotkey profile details
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_hotkey_profile
@router.patch("/hotkey-profiles/{profile_id}")
async def update_hotkey_profile(
    profile_id: str, body: UpdateHotkeyProfileRequest
) -> UpdateHotkeyProfileResponse:
    """Stub for `PATCH /hotkey-profiles/{profile_id}`.

    Client API: Modify hotkey profile
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_hotkey_profile
@router.delete("/hotkey-profiles/{profile_id}", status_code=204)
async def delete_hotkey_profile(profile_id: str) -> None:
    """Stub for `DELETE /hotkey-profiles/{profile_id}`.

    Client API: Delete hotkey profile
    """
    raise HTTPException(status_code=501, detail="Not implemented")
