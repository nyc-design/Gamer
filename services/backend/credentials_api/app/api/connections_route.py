"""Connections Route of the Credentials API: The providers a user can connect and the user's connections to them: sign in, finish the sign-in and sign out.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException
from gamer_shared.contracts.credentials_contracts.connections_contracts import (
    CompleteConnectionRequest,
    CompleteConnectionResponse,
    CreateConnectionRequest,
    CreateConnectionResponse,
    GetConnectionResponse,
    ListConnectionsResponse,
    ListProvidersResponse,
)

router = APIRouter(prefix="/api", tags=["connections-route"])


# STUB: list_providers
@router.get("/providers")
async def list_providers() -> ListProvidersResponse:
    """Stub for `GET /providers`.

    Client API: Show list of connected / not connected providers
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: list_connections
@router.get("/connections")
async def list_connections() -> ListConnectionsResponse:
    """Stub for `GET /connections`.

    Storage API: List a user's connected storage providers and debrid services
    Arcade API: Check whether a user has a Steam login
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_connection
@router.post("/connections")
async def create_connection(body: CreateConnectionRequest) -> CreateConnectionResponse:
    """Stub for `POST /connections`.

    Client API: Login to a cloud storage provider
    Client API: Login to a debrid service
    Client API: Login to Steam
    Client API: Add a Tailscale credential
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: get_connection
@router.get("/connections/{connection_id}")
async def get_connection(connection_id: str) -> GetConnectionResponse:
    """Stub for `GET /connections/{connection_id}`.

    Client API: Show login status while a provider waits for approval (such as the Steam QR code)
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: complete_connection
@router.post("/connections/{connection_id}/complete")
async def complete_connection(
    connection_id: str, body: CompleteConnectionRequest
) -> CompleteConnectionResponse:
    """Stub for `POST /connections/{connection_id}/complete`.

    Client API: Finish a login after the provider sends the user back to the web app
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_connection
@router.delete("/connections/{connection_id}", status_code=204)
async def delete_connection(connection_id: str) -> None:
    """Stub for `DELETE /connections/{connection_id}`.

    Client API: Logout from a provider
    """
    raise HTTPException(status_code=501, detail="Not implemented")
