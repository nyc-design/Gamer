"""Clients for calling other Gamer services.

One module per service (``library_client`` calls library-api), returning the
models in ``gamer_shared.contracts``. The modules are generated from each
service's OpenAPI schema by ``services/backend/scripts/generate_clients.py``.
A client takes the caller's
``InternalTransport``; each service builds the ones it needs on its own runtime::

    class ArcadeRuntime(ServiceRuntime):
        @cached_property
        def library_client(self) -> LibraryClient:
            return LibraryClient(self.internal_transport)
"""

from typing import Any

# A route passes this as `openapi_extra` when no Gamer service calls it, and the client generator then leaves the route out of the client.
# The Arcade Route is the example: only the Arcade Agent calls it, and the agent is written in Rust.
NO_GENERATED_CLIENT: dict[str, Any] = {"x-gamer-generated-client": False}
