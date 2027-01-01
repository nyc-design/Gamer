"""Game Details Page Route of the Client API: Serves the Game Details Page and the Save Slot Creation Modal. Each page or modal has one endpoint that loads what it shows, and the others are its actions.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException

from app.models.contracts.game_details_page_contracts import (
    CreateGameAssetRequest,
    CreateGameAssetResponse,
    CreateGameDlcRequest,
    CreateGameDlcResponse,
    CreateGameReleaseRequest,
    CreateGameReleaseResponse,
    CreateGameSaveSlotRequest,
    CreateGameSaveSlotResponse,
    DismissGameDlcWarningsResponse,
    DismissGameReleaseWarningsResponse,
    GetGameAdditionsResponse,
    GetGameResponse,
    MoveGameDlcRequest,
    MoveGameDlcResponse,
    MoveGameReleaseRequest,
    MoveGameReleaseResponse,
    ResolveGameCaptureResponse,
    ResolveGameFileResponse,
    SetGameDlcIdentificationRequest,
    SetGameDlcIdentificationResponse,
    SetGamePreferredReleaseRequest,
    SetGamePreferredReleaseResponse,
    SetGameReleaseExecutablePathRequest,
    SetGameReleaseExecutablePathResponse,
    SetGameReleaseIdentificationRequest,
    SetGameReleaseIdentificationResponse,
    UpdateGameCaptureRequest,
    UpdateGameCaptureResponse,
)

router = APIRouter(prefix="/api", tags=["game-details-page-route"])


# STUB: get_game
@router.get("/games/{game_id}")
async def get_game(game_id: str) -> GetGameResponse:
    """Stub for `GET /games/{game_id}`.

    Game Details Page: Game details, releases, DLC, sources, saves, and statuses
    Game Details Page: Show game / platform / manufacturer assets
    Game Details Page: Show captures for a game / save slot
    Game Details Page: List the source entries matched to the game, with their content type
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_game_additions
@router.get("/games/{game_id}/additions")
async def get_game_additions(game_id: str) -> GetGameAdditionsResponse:
    """Stub for `GET /games/{game_id}/additions`.

    Game Details Page: Release and DLC addition status
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: set_game_preferred_release
@router.put("/games/{game_id}/preferred-release")
async def set_game_preferred_release(
    game_id: str, body: SetGamePreferredReleaseRequest
) -> SetGamePreferredReleaseResponse:
    """Stub for `PUT /games/{game_id}/preferred-release`.

    Game Details Page: Choose the release that Play launches, or clear the choice so the most recently added release launches
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_game_release
@router.post("/games/releases")
async def create_game_release(
    body: CreateGameReleaseRequest,
) -> CreateGameReleaseResponse:
    """Stub for `POST /games/releases`.

    Game Details Page: Add a release of a game through ROM upload, torrent magnet, http link or a source entry
    Game Details Page: Add an update to a release, which creates a new release and keeps the old one
    Game Details Page: Replace a release of a game
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: set_game_release_identification
@router.put("/games/releases/{release_id}/identification")
async def set_game_release_identification(
    release_id: str, body: SetGameReleaseIdentificationRequest
) -> SetGameReleaseIdentificationResponse:
    """Stub for `PUT /games/releases/{release_id}/identification`.

    Game Details Page: Correct the identification of a release
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: set_game_release_executable_path
@router.put("/games/releases/{release_id}/executable-path")
async def set_game_release_executable_path(
    release_id: str, body: SetGameReleaseExecutablePathRequest
) -> SetGameReleaseExecutablePathResponse:
    """Stub for `PUT /games/releases/{release_id}/executable-path`.

    Game Details Page: Choose the file of a PC release that Play starts, from the files of the release, when Gamer found none or found the wrong one
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: move_game_release
@router.post("/games/releases/{release_id}/move")
async def move_game_release(
    release_id: str, body: MoveGameReleaseRequest
) -> MoveGameReleaseResponse:
    """Stub for `POST /games/releases/{release_id}/move`.

    Game Details Page: Move storage location of a release
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: dismiss_game_release_warnings
@router.post("/games/releases/{release_id}/dismiss-warnings")
async def dismiss_game_release_warnings(
    release_id: str,
) -> DismissGameReleaseWarningsResponse:
    """Stub for `POST /games/releases/{release_id}/dismiss-warnings`.

    Game Details Page: Dismiss identification warnings of a release
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_game_release
@router.delete("/games/releases/{release_id}", status_code=204)
async def delete_game_release(release_id: str) -> None:
    """Stub for `DELETE /games/releases/{release_id}`.

    Game Details Page: Release deletion
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_game_dlc
@router.post("/games/dlc")
async def create_game_dlc(body: CreateGameDlcRequest) -> CreateGameDlcResponse:
    """Stub for `POST /games/dlc`.

    Game Details Page: DLC addition through ROM upload, torrent magnet, http link or a source entry
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: set_game_dlc_identification
@router.put("/games/dlc/{dlc_id}/identification")
async def set_game_dlc_identification(
    dlc_id: str, body: SetGameDlcIdentificationRequest
) -> SetGameDlcIdentificationResponse:
    """Stub for `PUT /games/dlc/{dlc_id}/identification`.

    Game Details Page: Correct the identification of a DLC
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: move_game_dlc
@router.post("/games/dlc/{dlc_id}/move")
async def move_game_dlc(dlc_id: str, body: MoveGameDlcRequest) -> MoveGameDlcResponse:
    """Stub for `POST /games/dlc/{dlc_id}/move`.

    Game Details Page: Move storage location of a DLC
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: dismiss_game_dlc_warnings
@router.post("/games/dlc/{dlc_id}/dismiss-warnings")
async def dismiss_game_dlc_warnings(dlc_id: str) -> DismissGameDlcWarningsResponse:
    """Stub for `POST /games/dlc/{dlc_id}/dismiss-warnings`.

    Game Details Page: Dismiss identification warnings of a DLC
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_game_dlc
@router.delete("/games/dlc/{dlc_id}", status_code=204)
async def delete_game_dlc(dlc_id: str) -> None:
    """Stub for `DELETE /games/dlc/{dlc_id}`.

    Game Details Page: DLC deletion
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_game_asset
@router.post("/games/assets")
async def create_game_asset(body: CreateGameAssetRequest) -> CreateGameAssetResponse:
    """Stub for `POST /games/assets`.

    Game Details Page: Upload game / platform / manufacturer assets
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_game_asset
@router.delete("/games/assets/{asset_id}", status_code=204)
async def delete_game_asset(asset_id: str) -> None:
    """Stub for `DELETE /games/assets/{asset_id}`.

    Game Details Page: Delete game / platform / manufacturer assets
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: resolve_game_file
@router.get("/games/files/{file_id}/resolve")
async def resolve_game_file(file_id: str) -> ResolveGameFileResponse:
    """Stub for `GET /games/files/{file_id}/resolve`.

    Game Details Page: Download a file of a release or a DLC
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: resolve_game_capture
@router.get("/games/captures/{capture_id}/resolve")
async def resolve_game_capture(capture_id: str) -> ResolveGameCaptureResponse:
    """Stub for `GET /games/captures/{capture_id}/resolve`.

    Game Details Page: Download / view capture for a game / save slot
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: update_game_capture
@router.patch("/games/captures/{capture_id}")
async def update_game_capture(
    capture_id: str, body: UpdateGameCaptureRequest
) -> UpdateGameCaptureResponse:
    """Stub for `PATCH /games/captures/{capture_id}`.

    Game Details Page: Rename a capture or change its caption
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_game_capture
@router.delete("/games/captures/{capture_id}", status_code=204)
async def delete_game_capture(capture_id: str) -> None:
    """Stub for `DELETE /games/captures/{capture_id}`.

    Game Details Page: Delete capture for a game / save slot
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_game_save_slot
@router.post("/games/save-slots")
async def create_game_save_slot(
    body: CreateGameSaveSlotRequest,
) -> CreateGameSaveSlotResponse:
    """Stub for `POST /games/save-slots`.

    Save Slot Creation Modal: Create an empty save slot
    Save Slot Creation Modal: Create a save slot from uploaded save version, which becomes the first version of the branch the slot is pinned to
    """
    raise HTTPException(status_code=501, detail="Not implemented")
