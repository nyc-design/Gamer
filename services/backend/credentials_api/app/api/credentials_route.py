"""Credentials Route of the Credentials API: Hands the credentials of one connection to the internal API that needs them, and issues Tailscale keys for arcades.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.contracts.credentials_contracts.credentials_contracts import (
    CreateConnectionAuthKeyRequest,
    CreateConnectionAuthKeyResponse,
    ListConnectionCredentialsResponse,
)

router = APIRouter(prefix="/api", tags=["credentials-route"])


# STUB: list_connection_credentials
@router.get("/connections/{connection_id}/credentials")
async def list_connection_credentials(
    connection_id: str,
) -> ListConnectionCredentialsResponse:
    """Stub for `GET /connections/{connection_id}/credentials`.

    Storage API: Get a user's credentials for a cloud storage provider
    Storage API: Get a user's credentials for a debrid service
    Arcade API: Get a user's Steam login to install or launch a Steam game
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_connection_auth_key
@router.post("/connections/{connection_id}/auth-keys")
async def create_connection_auth_key(
    connection_id: str, body: CreateConnectionAuthKeyRequest
) -> CreateConnectionAuthKeyResponse:
    """Stub for `POST /connections/{connection_id}/auth-keys`.

    Arcade API: Get a Tailscale key for an arcade joining the user's tailnet
    """
    raise HTTPException(status_code=501, detail="Not implemented")
