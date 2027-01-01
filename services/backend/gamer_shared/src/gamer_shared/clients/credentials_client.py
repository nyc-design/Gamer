# gamer_shared/clients/credentials_client.py

"""Calls to credentials-api, one method per endpoint, named after its route function.

Generated from credentials-api's OpenAPI schema by
services/backend/scripts/generate_clients.py. Do not edit: change the route or
its contract in ``credentials_contracts``, then regenerate.
"""

from __future__ import annotations

from gamer_shared.contracts.credentials_contracts import CompleteConnectionRequest, CompleteConnectionResponse, CreateConnectionAuthKeyRequest, CreateConnectionAuthKeyResponse, CreateConnectionRequest, CreateConnectionResponse, GetConnectionResponse, ListConnectionCredentialsResponse, ListConnectionsResponse, ListProvidersResponse
from gamer_shared.core.services import Service
from gamer_shared.http.internal_transport import InternalTransport
from pydantic import TypeAdapter


class CredentialsClient:
    def __init__(self, transport: InternalTransport) -> None:
        self.transport = transport


    async def list_providers(self, *, on_behalf_of: str | None = None) -> ListProvidersResponse:
        """``GET /api/providers``: Stub for `GET /providers`.

Client API: Show list of connected / not connected providers
        """

        response = await self.transport.get(Service.CREDENTIALS_API, "/api/providers", on_behalf_of=on_behalf_of)

        return ListProvidersResponse.model_validate(response.json())


    async def list_connections(self, *, on_behalf_of: str | None = None) -> ListConnectionsResponse:
        """``GET /api/connections``: Stub for `GET /connections`.

Storage API: List a user's connected storage providers and debrid services
Arcade API: Check whether a user has a Steam login
        """

        response = await self.transport.get(Service.CREDENTIALS_API, "/api/connections", on_behalf_of=on_behalf_of)

        return ListConnectionsResponse.model_validate(response.json())


    async def create_connection(self, body: CreateConnectionRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateConnectionResponse:
        """``POST /api/connections``: Stub for `POST /connections`.

Client API: Login to a cloud storage provider
Client API: Login to a debrid service
Client API: Login to Steam
Client API: Add a Tailscale credential
        """

        response = await self.transport.post(Service.CREDENTIALS_API, "/api/connections", json=TypeAdapter(CreateConnectionRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateConnectionResponse.model_validate(response.json())


    async def get_connection(self, connection_id: str, *, on_behalf_of: str | None = None) -> GetConnectionResponse:
        """``GET /api/connections/{connection_id}``: Stub for `GET /connections/{connection_id}`.

Client API: Show login status while a provider waits for approval (such as the Steam QR code)
        """

        response = await self.transport.get(Service.CREDENTIALS_API, f"/api/connections/{connection_id}", on_behalf_of=on_behalf_of)

        return GetConnectionResponse.model_validate(response.json())


    async def delete_connection(self, connection_id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:
        """``DELETE /api/connections/{connection_id}``: Stub for `DELETE /connections/{connection_id}`.

Client API: Logout from a provider
        """

        await self.transport.delete(Service.CREDENTIALS_API, f"/api/connections/{connection_id}", on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)


    async def complete_connection(self, connection_id: str, body: CompleteConnectionRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CompleteConnectionResponse:
        """``POST /api/connections/{connection_id}/complete``: Stub for `POST /connections/{connection_id}/complete`.

Client API: Finish a login after the provider sends the user back to the web app
        """

        response = await self.transport.post(Service.CREDENTIALS_API, f"/api/connections/{connection_id}/complete", json=TypeAdapter(CompleteConnectionRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CompleteConnectionResponse.model_validate(response.json())


    async def list_connection_credentials(self, connection_id: str, *, on_behalf_of: str | None = None) -> ListConnectionCredentialsResponse:
        """``GET /api/connections/{connection_id}/credentials``: Stub for `GET /connections/{connection_id}/credentials`.

Storage API: Get a user's credentials for a cloud storage provider
Storage API: Get a user's credentials for a debrid service
Arcade API: Get a user's Steam login to install or launch a Steam game
        """

        response = await self.transport.get(Service.CREDENTIALS_API, f"/api/connections/{connection_id}/credentials", on_behalf_of=on_behalf_of)

        return ListConnectionCredentialsResponse.model_validate(response.json())


    async def create_connection_auth_key(self, connection_id: str, body: CreateConnectionAuthKeyRequest, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> CreateConnectionAuthKeyResponse:
        """``POST /api/connections/{connection_id}/auth-keys``: Stub for `POST /connections/{connection_id}/auth-keys`.

Arcade API: Get a Tailscale key for an arcade joining the user's tailnet
        """

        response = await self.transport.post(Service.CREDENTIALS_API, f"/api/connections/{connection_id}/auth-keys", json=TypeAdapter(CreateConnectionAuthKeyRequest).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)

        return CreateConnectionAuthKeyResponse.model_validate(response.json())
