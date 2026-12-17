"""Pagination on a real FastAPI route, driven through TestClient."""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from gamer_shared.pagination import DEFAULT_LIMIT, MAX_LIMIT, Page, PageQuery
from pydantic import BaseModel


class Row(BaseModel):
    id: int


ROWS = [Row(id=number) for number in range(120)]


@pytest.fixture
def client() -> TestClient:
    app = FastAPI()

    @app.get("/rows")
    async def rows(page: PageQuery, even: bool = False) -> Page[Row]:  # pyright: ignore[reportUnusedFunction]
        matches = [row for row in ROWS if not even or row.id % 2 == 0]

        return page.page(
            matches[page.offset : page.offset + page.limit], total=len(matches)
        )

    return TestClient(app)


def test_defaults_return_the_first_page(client: TestClient) -> None:
    body = client.get("/rows").json()

    assert body["limit"] == DEFAULT_LIMIT
    assert body["offset"] == 0
    assert body["total"] == 120
    assert [item["id"] for item in body["items"]] == list(range(DEFAULT_LIMIT))


def test_limit_and_offset_select_the_page(client: TestClient) -> None:
    body = client.get("/rows", params={"limit": 10, "offset": 115}).json()

    assert [item["id"] for item in body["items"]] == [115, 116, 117, 118, 119]
    assert (body["total"], body["limit"], body["offset"]) == (120, 10, 115)


def test_route_filters_sit_beside_the_page_params(client: TestClient) -> None:
    body = client.get("/rows", params={"even": "true", "limit": 3}).json()

    assert body["total"] == 60
    assert [item["id"] for item in body["items"]] == [0, 2, 4]


@pytest.mark.parametrize(
    "params",
    [{"limit": 0}, {"limit": MAX_LIMIT + 1}, {"offset": -1}, {"limit": "many"}],
)
def test_out_of_range_params_are_rejected(
    client: TestClient, params: dict[str, object]
) -> None:
    assert client.get("/rows", params=params).status_code == 422


def test_openapi_documents_the_params_and_the_envelope(client: TestClient) -> None:
    schema = client.get("/openapi.json").json()
    parameters = {
        parameter["name"]: parameter["schema"]
        for parameter in schema["paths"]["/rows"]["get"]["parameters"]
    }

    assert parameters["limit"]["maximum"] == MAX_LIMIT
    assert parameters["offset"]["minimum"] == 0
    assert set(schema["components"]["schemas"]["Page_Row_"]["required"]) == {
        "items",
        "total",
        "limit",
        "offset",
    }
