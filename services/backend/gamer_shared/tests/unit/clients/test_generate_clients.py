"""The client generator on route shapes runtime-api does not have yet."""

from __future__ import annotations

import importlib.util
from pathlib import Path

from fastapi import FastAPI
from gamer_shared.contracts.runtime_contracts import SessionAction
from gamer_shared.pagination import Page, PageQuery

SCRIPT = Path(__file__).resolve().parents[4] / "scripts/generate_clients.py"


def render(app: FastAPI) -> str:
    spec = importlib.util.spec_from_file_location("generate_clients", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    source = module.render("runtime", app.openapi())

    compile(source, "runtime_client.py", "exec")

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
        'self.transport.get_all_pages(Service.RUNTIME_API, "/nodes", params={key: value for key, value in {"kind": kind}.items() if value is not None}, on_behalf_of=on_behalf_of)'
        in source
    )

    # Path parameters and the body are positional; writes take an idempotency key.
    assert (
        "async def patch_node(self, id: str, body: SessionAction, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> SessionAction:"
        in source
    )
    assert (
        'self.transport.patch(Service.RUNTIME_API, f"/nodes/{id}", json=TypeAdapter(SessionAction).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)'
        in source
    )

    assert (
        "async def delete_node(self, id: str, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> None:"
        in source
    )
    assert "from gamer_shared.pagination import Page" in source
