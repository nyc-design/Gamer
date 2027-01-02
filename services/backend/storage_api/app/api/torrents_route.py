"""Torrents Route of the Storage API: Says whether a debrid service already has a torrent cached.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.contracts.storage_contracts.torrents_contracts import (
    GetTorrentResponse,
)

router = APIRouter(prefix="/api/torrents", tags=["torrents-route"])


# STUB: get_torrent
@router.get("/{info_hash}")
async def get_torrent(info_hash: str) -> GetTorrentResponse:
    """Stub for `GET /torrents/{info_hash}`.

    Games API: Check if a torrent is cached
    """
    raise HTTPException(status_code=501, detail="Not implemented")
