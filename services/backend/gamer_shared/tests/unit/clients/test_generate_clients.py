"""The client generator on route shapes arcade-api does not have yet."""

from __future__ import annotations

import importlib.util
from pathlib import Path

from fastapi import FastAPI, Request, Response
from gamer_shared.clients import NO_GENERATED_CLIENT
from gamer_shared.contracts.arcade_contracts import SessionAction
from gamer_shared.pagination import Page, PageQuery
from pydantic import BaseModel

SCRIPT = Path(__file__).resolve().parents[4] / "scripts/generate_clients.py"


class AgentOnly(BaseModel):
    """Not in the contracts module, as the Arcade Route's models are not."""

    value: str


def render(app: FastAPI) -> str:
    spec = importlib.util.spec_from_file_location("generate_clients", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    source = module.render("arcade", app.openapi())

    compile(source, "arcade_client.py", "exec")

    return source


def test_methods_follow_the_route_signature() -> None:
    app = FastAPI(generate_unique_id_function=lambda route: route.name)

    @app.get("/nodes")
    async def get_nodes(
        page: PageQuery, kind: str | None = None
    ) -> Page[SessionAction]: ...

    @app.patch("/nodes/{id}")
    async def patch_node(id: str, body: SessionAction) -> SessionAction: ...

    @app.delete("/nodes/{id}", status_code=204)
    async def delete_node(id: str) -> None: ...

    source = render(app)

    # An unset filter is left off the query string; the Page is the whole body.
    assert (
        "async def get_nodes(self, *, kind: str | None = None, limit: int = 50, offset: int = 0, on_behalf_of: str | None = None) -> Page[SessionAction]:"
        in source
    )
    assert (
        'params={key: value for key, value in {"kind": kind, "limit": limit, "offset": offset}.items() if value is not None}'
        in source
    )
    assert (
        "async def get_nodes_all_pages(self, *, kind: str | None = None, on_behalf_of: str | None = None) -> list[SessionAction]:"
        in source
    )
    assert (
        'self.transport.get_all_pages(Service.ARCADE_API, "/nodes", params={key: value for key, value in {"kind": kind}.items() if value is not None}, on_behalf_of=on_behalf_of)'
        in source
    )

    # Path parameters and the body are positional; writes take an idempotency key.
    assert (
        "async def patch_node(self, id: str, body: SessionAction, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SessionAction:"
        in source
    )
    assert (
        'self.transport.patch(Service.ARCADE_API, f"/nodes/{id}", json=TypeAdapter(SessionAction).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)'
        in source
    )

    assert (
        "async def delete_node(self, id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:"
        in source
    )
    assert "from gamer_shared.pagination import Page" in source


def test_a_route_marked_no_generated_client_gets_no_method() -> None:
    app = FastAPI(generate_unique_id_function=lambda route: route.name)

    @app.get("/nodes/{id}")
    async def get_node(id: str) -> SessionAction: ...

    @app.post("/claim", openapi_extra=NO_GENERATED_CLIENT)
    async def claim(body: AgentOnly) -> AgentOnly: ...

    source = render(app)

    assert "async def get_node(" in source
    assert "claim" not in source
    assert "AgentOnly" not in source
    # The route stays in the schema, for callers that are not Gamer services.
    assert "/claim" in app.openapi()["paths"]


BINARY = {
    "content": {
        "application/octet-stream": {"schema": {"type": "string", "format": "binary"}}
    }
}


def test_a_route_sends_and_receives_raw_bytes() -> None:
    app = FastAPI(generate_unique_id_function=lambda route: route.name)

    @app.post("/files", openapi_extra={"requestBody": BINARY | {"required": True}})
    async def add_file(request: Request, name: str) -> SessionAction: ...

    @app.post("/nodes", openapi_extra={"requestBody": BINARY})
    async def add_node(request: Request) -> SessionAction: ...

    # A second 2xx answer without a body, as a route gives for a file that does not exist yet.
    @app.get(
        "/files/{id}",
        response_class=Response,
        responses={200: BINARY, 204: {"description": "No file"}},
    )
    async def get_file(id: str) -> Response: ...

    source = render(app)

    # A required body is positional. The answer is JSON, so the method returns the model.
    assert (
        "async def add_file(self, name: str, content: bytes | AsyncIterable[bytes], *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SessionAction:"
        in source
    )
    assert (
        'self.transport.post(Service.ARCADE_API, "/files", params={"name": name}, content=content, headers={"Content-Type": "application/octet-stream"}, on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)'
        in source
    )
    assert (
        "async def add_node(self, *, content: bytes | AsyncIterable[bytes] | None = None, on_behalf_of"
        in source
    )

    # An answer of raw bytes is yielded unread, with its status code and headers.
    assert (
        "    @asynccontextmanager\n    async def get_file(self, id: str, *, on_behalf_of: str | None = None) -> AsyncIterator[httpx.Response]:"
        in source
    )
    assert (
        'async with self.transport.stream(Service.ARCADE_API, "GET", f"/files/{id}", on_behalf_of=on_behalf_of) as response:\n            yield response'
        in source
    )
    assert source.count("@asynccontextmanager") == 1
    assert "from collections.abc import AsyncIterable, AsyncIterator" in source
    assert "from contextlib import asynccontextmanager" in source
    assert "import httpx" in source
