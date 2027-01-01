"""Assets Route of the Games API: Artwork of games, platforms and manufacturers, shipped or uploaded by a user.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.contracts.games_contracts.assets_contracts import (
    CreateAssetRequest,
    CreateAssetResponse,
    ListAssetsResponse,
)

router = APIRouter(prefix="/api", tags=["assets-route"])


# STUB: list_assets
@router.get("/assets")
async def list_assets() -> ListAssetsResponse:
    """Stub for `GET /assets`.

    Client API: Get Platform assets
    Client API: Get Game assets
    Client API: Get Manufacturer assets
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_asset
@router.post("/assets")
async def create_asset(body: CreateAssetRequest) -> CreateAssetResponse:
    """Stub for `POST /assets`.

    Client API: Upload game/platform/manufacturer assets
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_asset
@router.delete("/assets/{asset_id}", status_code=204)
async def delete_asset(asset_id: str) -> None:
    """Stub for `DELETE /assets/{asset_id}`.

    Client API: Delete game/platform/manufacturer assets
    """
    raise HTTPException(status_code=501, detail="Not implemented")
