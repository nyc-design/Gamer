"""The client generator on route shapes arcade-api does not have yet."""

from __future__ import annotations

import importlib.util
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Any

import httpx
from fastapi import FastAPI, Response, UploadFile
from gamer_shared.clients import NO_GENERATED_CLIENT
from gamer_shared.contracts.arcade_contracts import GetSessionResponse
from gamer_shared.http.files import FILE_RESPONSE, FilePart, JsonPart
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
    ) -> Page[GetSessionResponse]: ...

    @app.patch("/nodes/{id}")
    async def patch_node(id: str, body: GetSessionResponse) -> GetSessionResponse: ...

    @app.delete("/nodes/{id}", status_code=204)
    async def delete_node(id: str) -> None: ...

    source = render(app)

    # An unset filter is left off the query string; the Page is the whole body.
    assert (
        "async def get_nodes(self, *, kind: str | None = None, limit: int = 50, offset: int = 0, on_behalf_of: str | None = None) -> Page[GetSessionResponse]:"
        in source
    )
    assert (
        'params={key: value for key, value in {"kind": kind, "limit": limit, "offset": offset}.items() if value is not None}'
        in source
    )
    assert (
        "async def get_nodes_all_pages(self, *, kind: str | None = None, on_behalf_of: str | None = None) -> list[GetSessionResponse]:"
        in source
    )
    assert (
        'self.transport.get_all_pages(Service.ARCADE_API, "/nodes", params={key: value for key, value in {"kind": kind}.items() if value is not None}, on_behalf_of=on_behalf_of)'
        in source
    )

    # Path parameters and the body are positional; writes take an idempotency key.
    assert (
        "async def patch_node(self, id: str, body: GetSessionResponse, *, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> GetSessionResponse:"
        in source
    )
    assert (
        'self.transport.patch(Service.ARCADE_API, f"/nodes/{id}", json=TypeAdapter(GetSessionResponse).dump_python(body, mode="json", exclude_unset=True), on_behalf_of=on_behalf_of, idempotency_key=idempotency_key)'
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
    async def get_node(id: str) -> GetSessionResponse: ...

    @app.post("/claim", openapi_extra=NO_GENERATED_CLIENT)
    async def claim(body: AgentOnly) -> AgentOnly: ...

    source = render(app)

    assert "async def get_node(" in source
    assert "claim" not in source
    assert "AgentOnly" not in source
    # The route stays in the schema, for callers that are not Gamer services.
    assert "/claim" in app.openapi()["paths"]


class AsgiTransport:
    """Stands in for `InternalTransport`: sends a generated method's call straight to a FastAPI app."""

    def __init__(self, app: FastAPI) -> None:
        self.client = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        )

    async def post(self, service: Any, path: str, **kwargs: Any) -> httpx.Response:
        kwargs.pop("on_behalf_of"), kwargs.pop("idempotency_key")

        return await self.client.post(path, **kwargs)

    @asynccontextmanager
    async def stream(self, service: Any, method: str, path: str, **kwargs: Any):
        kwargs.pop("on_behalf_of")

        async with self.client.stream(method, path, **kwargs) as response:
            yield response


def file_app() -> FastAPI:
    """An app with one route that takes files beside its request model, and one that returns a file."""

    app = FastAPI(generate_unique_id_function=lambda route: route.name)

    @app.post("/nodes/{id}/files")
    async def add_node_file(
        id: str,
        body: Annotated[GetSessionResponse, JsonPart(GetSessionResponse)],
        file: UploadFile,
        thumbnail: UploadFile | None = None,
    ) -> dict[str, str | int | None]:
        return {
            "id": id,
            "file_name": file.filename,
            "size": len(await file.read()),
            "thumbnail_name": thumbnail.filename if thumbnail else None,
        }

    @app.get("/nodes/{id}/export", **FILE_RESPONSE)
    async def export_node(id: str, format: str | None = None) -> Response:
        return Response(
            f"{id}:{format}".encode(), media_type="application/octet-stream"
        )

    return app


def test_a_route_with_files_gets_a_multipart_method() -> None:
    source = render(file_app())

    # The request model is still `body`, a required file is positional and an optional one is a keyword.
    assert (
        "async def add_node_file(self, id: str, body: GetSessionResponse, file: FilePart, *, thumbnail: FilePart | None = None, on_behalf_of: str | None = None, idempotency_key: str | None = None) -> dict[str, Any]:"
        in source
    )
    assert (
        'data={"request": TypeAdapter(GetSessionResponse).dump_json(body, exclude_unset=True).decode()}, files={name: part.as_httpx() for name, part in {"file": file, "thumbnail": thumbnail}.items() if part is not None}'
        in source
    )
    assert "from gamer_shared.http.files import FilePart" in source


def test_a_route_that_returns_a_file_gets_a_streaming_method() -> None:
    source = render(file_app())

    assert (
        "    @asynccontextmanager\n    async def export_node(self, id: str, *, format: str | None = None, on_behalf_of: str | None = None) -> AsyncIterator[httpx.Response]:"
        in source
    )
    assert (
        'async with self.transport.stream(Service.ARCADE_API, "GET", f"/nodes/{id}/export", params={key: value for key, value in {"format": format}.items() if value is not None}, on_behalf_of=on_behalf_of) as response:'
        in source
    )
    assert "from contextlib import asynccontextmanager" in source
    assert "import httpx" in source


async def test_the_generated_file_methods_reach_their_routes() -> None:
    app = file_app()
    namespace: dict[str, Any] = {}
    # The generated source is this repository's own output, run to call its methods.
    exec(compile(render(app), "arcade_client.py", "exec"), namespace)  # noqa: S102
    client = namespace["ArcadeClient"](AsgiTransport(app))

    sent = await client.add_node_file(
        "n1",
        GetSessionResponse(),
        FilePart("save.sram", b"12345"),
        thumbnail=FilePart("shot.png", b"png", "image/png"),
    )

    assert sent == {
        "id": "n1",
        "file_name": "save.sram",
        "size": 5,
        "thumbnail_name": "shot.png",
    }

    async with client.export_node("n1", format="zip") as response:
        assert await response.aread() == b"n1:zip"


async def test_a_json_part_that_does_not_fit_its_model_answers_422() -> None:
    app = FastAPI()

    @app.post("/things")
    async def add_thing(
        body: Annotated[AgentOnly, JsonPart(AgentOnly)], file: UploadFile
    ) -> AgentOnly:
        return body

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        files = {"file": ("a.bin", b"1")}
        accepted = await client.post(
            "/things", data={"request": '{"value": "kept"}'}, files=files
        )
        refused = await client.post("/things", data={"request": "{}"}, files=files)

    assert accepted.json() == {"value": "kept"}
    assert refused.status_code == 422
    # The error names the field inside the JSON part, as it would for a JSON body.
    assert refused.json()["detail"][0]["loc"] == ["body", "request", "value"]
