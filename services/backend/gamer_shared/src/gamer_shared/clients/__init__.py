"""Clients for calling other Gamer services.

One module per service (``library_client`` calls library-api), returning the
models in ``gamer_shared.contracts``. The modules are generated from each
service's OpenAPI schema by ``services/backend/scripts/generate_clients.py``.
A client takes the caller's
``InternalTransport``; each service builds the ones it needs on its own runtime::

    class RuntimeApiRuntime(ServiceRuntime):
        @cached_property
        def library_client(self) -> LibraryClient:
            return LibraryClient(self.internal_transport)
"""
