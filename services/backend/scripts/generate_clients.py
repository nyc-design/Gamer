# scripts/generate_clients.py

"""Writes ``gamer_shared/clients/<service>_client.py`` from each service's OpenAPI schema.

From the repo root, after ``uv sync --all-packages``::

    uv run python services/backend/scripts/generate_clients.py           # rewrite the clients
    uv run python services/backend/scripts/generate_clients.py --check   # fail if one is stale (CI)

Every uv workspace member with an ``app/main.py`` and a
``gamer_shared/contracts/<service>_contracts`` module or package gets a client; a service
without contracts has nothing for another service to call. Per operation the
client gets one method:

- named by the ``operationId``, which a service sets to the route function's
  name (``generate_unique_id_function=lambda route: route.name``);
- taking the route's path and query parameters and its JSON body, required
  ones positionally, the rest as keywords with the route's defaults;
- returning the route's response model, imported from
  ``gamer_shared.contracts.<service>_contracts``. Models are never
  generated: a route answering with a class that is not in that module fails
  the run.

A route taking ``limit`` and ``offset`` and answering with a ``Page`` (itself,
or in one field of its model) also gets ``<name>_all_pages``.

A route that takes a file is one multipart request (``gamer_shared.http.files``).
Its method takes the request model as ``body`` and each ``UploadFile`` as a
``FilePart``. A route declared with ``FILE_RESPONSE`` answers with bytes, so its
method is an async context manager that yields the ``httpx.Response`` before
the body is read.

A route declared with ``openapi_extra=NO_GENERATED_CLIENT`` (from
``gamer_shared.clients``) gets no method, and its models need not be in the
contracts module. That is for a route no Gamer service calls, such as the
Arcade Route, which only the Rust Arcade Agent calls.
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any

from gamer_shared.clients import NO_GENERATED_CLIENT
from gamer_shared.http.files import FILE_MEDIA_TYPE, JSON_PART_MODEL_KEY
from jinja2 import Environment, FileSystemLoader, StrictUndefined

BACKEND = Path(__file__).resolve().parents[1]
ROOT = BACKEND.parents[1]
CLIENTS = BACKEND / "gamer_shared/src/gamer_shared/clients"

METHODS = ("get", "post", "put", "patch", "delete")
PRIMITIVES = {
    "string": "str",
    "integer": "int",
    "number": "float",
    "boolean": "bool",
    "null": "None",
}
PAGE_PARAMS = {"limit", "offset"}
# The standard library packages a client can import from, whose imports are written first.
STANDARD_LIBRARY = {"collections", "contextlib", "typing"}
# The key a route sets to False in its OpenAPI operation to be left out.
(CLIENT_FLAG,) = NO_GENERATED_CLIENT
ZITADEL_SETTINGS = (
    "ZITADEL_ISSUER",
    "ZITADEL_PROJECT_ID",
    "ZITADEL_CLIENT_ID",
    "ZITADEL_CLIENT_SECRET",
)


class Schema:
    """One service's OpenAPI document, rendered as the Python a client needs."""

    def __init__(self, name: str, document: dict[str, Any]) -> None:
        self.name = name
        self.document = document
        self.components: dict[str, Any] = document.get("components", {}).get(
            "schemas", {}
        )
        self.contracts = importlib.import_module(
            f"gamer_shared.contracts.{name}_contracts"
        )

    def type_of(self, schema: dict[str, Any]) -> str:
        if ref := schema.get("$ref"):
            component = ref.rsplit("/", 1)[-1]
            # FastAPI titles a generic as it is written: Page[LibraryNode].
            written = self.components[component].get("title", component)

            for model in re.findall(r"\w+", written):
                if model != "Page" and not hasattr(self.contracts, model):
                    raise SystemExit(
                        f"{self.name}-api uses {model}, which is not defined in contracts/{self.name}_contracts.py"
                    )

            return written

        if options := schema.get("anyOf") or schema.get("oneOf"):
            return " | ".join(self.type_of(option) for option in options)

        if schema.get("type") == "array":
            return f"list[{self.type_of(schema.get('items', {}))}]"

        if schema.get("type") == "object":
            return "dict[str, Any]"

        return PRIMITIVES.get(schema.get("type", ""), "Any")

    def methods(self) -> list[dict[str, Any]]:
        methods = []

        for path, operations in self.document.get("paths", {}).items():
            for verb in METHODS:
                operation = operations.get(verb)

                if operation and operation.get(CLIENT_FLAG, True):
                    methods += self.methods_of(verb, path, operation)

        return methods

    def methods_of(
        self, verb: str, path: str, operation: dict[str, Any]
    ) -> list[dict[str, Any]]:
        parameters = [
            parameter
            for parameter in operation.get("parameters", [])
            if parameter["in"] in ("path", "query")
        ]
        query = [
            parameter["name"] for parameter in parameters if parameter["in"] == "query"
        ]
        required, optional, nullable = [], [], False

        for parameter in parameters:
            annotation = self.type_of(parameter["schema"])

            if parameter.get("required"):
                required.append(f"{parameter['name']}: {annotation}")
            elif (default := parameter["schema"].get("default")) is None:
                nullable = nullable or parameter["in"] == "query"
                optional.append(
                    f"{parameter['name']}: {annotation if 'None' in annotation else annotation + ' | None'} = None"
                )
            else:
                optional.append(f"{parameter['name']}: {annotation} = {default!r}")

        body = _json_schema(operation.get("requestBody", {}))
        succeeded = next(
            (
                response
                for code, response in operation.get("responses", {}).items()
                if code.startswith("2")
            ),
            {},
        )
        returned = _json_schema(succeeded)
        returns_file = FILE_MEDIA_TYPE in succeeded.get("content", {})
        returns = self.type_of(returned) if returned is not None else "None"

        if body is not None:
            required.append(f"body: {self.type_of(body)}")

        form = self.form_of(operation)
        required += form["required"]
        optional += form["optional"]

        method = {
            "name": operation["operationId"],
            "verb": verb,
            "route": f"{verb.upper()} {path}",
            "path": path,
            "doc": operation.get("description", "").strip(),
            "arguments": required
            + ["*"]
            + optional
            + ["on_behalf_of: str | None = None"]
            + ([] if verb == "get" else ["idempotency_key: str | None = None"]),
            "query": query,
            # httpx would send an unset parameter as an empty string.
            "drop_unset": nullable,
            "body": self.type_of(body) if body is not None else None,
            # A multipart request: the model sent as JSON in one form field, and the files.
            "json_part": form["json_part"],
            "json_part_model": form["json_part_model"],
            "files": form["files"],
            "returns": "AsyncIterator[httpx.Response]" if returns_file else returns,
            "returns_file": returns_file,
            # A single contract model validates itself; anything else needs an adapter.
            "is_model": hasattr(self.contracts, returns),
            "idempotent": verb != "get",
        }

        if returns_file and (body is not None or form["files"] or form["json_part"]):
            raise SystemExit(
                f"{self.name}-api: {method['route']} answers with a file and takes a body, which the client generator does not support"
            )

        if verb != "get" or not PAGE_PARAMS <= set(query) or returned is None:
            return [method]

        page_key, item = self.page_of(returned)

        if item is None:
            return [method]

        every_page = method | {
            "name": f"{method['name']}_all_pages",
            "arguments": [
                argument
                for argument in method["arguments"]
                if argument.split(":")[0] not in PAGE_PARAMS
            ],
            "query": [name for name in query if name not in PAGE_PARAMS],
            "page_key": page_key,
            "returns": f"list[{item}]",
        }

        return [method, every_page]

    def form_of(self, operation: dict[str, Any]) -> dict[str, Any]:
        """The method arguments of a multipart request body, and what the method sends for them.

        Returns empty lists and ``None`` names for an operation that takes no multipart body.
        """

        form: dict[str, Any] = {
            "required": [],
            "optional": [],
            "json_part": None,
            "json_part_model": None,
            "files": [],
        }
        schema = (
            operation.get("requestBody", {})
            .get("content", {})
            .get("multipart/form-data", {})
            .get("schema")
        )

        if schema is None:
            return form

        if ref := schema.get("$ref"):
            schema = self.components[ref.rsplit("/", 1)[-1]]

        for field, field_schema in schema.get("properties", {}).items():
            is_required = field in schema.get("required", [])
            options = field_schema.get("anyOf", [field_schema])

            if model := field_schema.get(JSON_PART_MODEL_KEY):
                if not hasattr(self.contracts, model) or not is_required:
                    raise SystemExit(
                        f"{self.name}-api: the JSON part of {operation['operationId']} must be a required model of contracts/{self.name}_contracts.py, and {model} is not"
                    )

                form["json_part"], form["json_part_model"] = field, model
                # The model comes before the files, wherever FastAPI lists its field.
                form["required"].insert(0, f"body: {model}")
            elif any(option.get("format") == "binary" for option in options):
                form["files"].append(field)

                if is_required:
                    form["required"].append(f"{field}: FilePart")
                else:
                    form["optional"].append(f"{field}: FilePart | None = None")
            else:
                raise SystemExit(
                    f"{self.name}-api: the form field {field} of {operation['operationId']} is neither a file nor a JsonPart, which the client generator does not support"
                )

        return form

    def page_of(self, schema: dict[str, Any]) -> tuple[str | None, str | None]:
        """Where a response keeps its ``Page`` (``None`` for the whole body) and the item type."""

        if page := re.fullmatch(r"Page\[(.+)\]", self.type_of(schema)):
            return None, page[1]

        properties = self.components.get(
            schema.get("$ref", "").rsplit("/", 1)[-1], {}
        ).get("properties", {})
        pages = [
            (key, page[1])
            for key, value in properties.items()
            if (page := re.fullmatch(r"Page\[(.+)\]", self.type_of(value)))
        ]

        return pages[0] if len(pages) == 1 else (None, None)


def _json_schema(holder: dict[str, Any]) -> dict[str, Any] | None:
    return holder.get("content", {}).get("application/json", {}).get("schema")


def render(name: str, document: dict[str, Any]) -> str | None:
    schema = Schema(name, document)
    methods = schema.methods()

    if not methods:
        return None

    if duplicates := {
        method["name"]
        for method in methods
        if [other["name"] for other in methods].count(method["name"]) > 1
    }:
        raise SystemExit(
            f"{name}-api has more than one route function named {', '.join(sorted(duplicates))}"
        )

    environment = Environment(
        loader=FileSystemLoader(Path(__file__).parent),
        undefined=StrictUndefined,
        keep_trailing_newline=True,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    body = environment.get_template("client.py.jinja").render(
        name=name, methods=methods
    )

    # Import only what the methods ended up naming.
    # A model only named in a route's docstring (always in backticks there) is not an import the code needs.
    contracts = sorted(
        model
        for model in vars(schema.contracts)
        if model[0].isupper()
        and re.search(rf"(?<!`)\b{model}\b", body)
        and model != "Page"
    )
    imports = [
        "from collections.abc import AsyncIterator" if "AsyncIterator[" in body else "",
        "from contextlib import asynccontextmanager"
        if "@asynccontextmanager" in body
        else "",
        "from typing import Any" if re.search(r"\bAny\b", body) else "",
        "import httpx" if "httpx.Response" in body else "",
        "from gamer_shared.http.files import FilePart" if "FilePart" in body else "",
        "from pydantic import TypeAdapter" if "TypeAdapter(" in body else "",
        f"from gamer_shared.contracts.{name}_contracts import {', '.join(contracts)}"
        if contracts
        else "",
        "from gamer_shared.http.internal_transport import InternalTransport",
        "from gamer_shared.pagination import Page"
        if re.search(r"\bPage\[", body)
        else "",
        "from gamer_shared.core.services import Service",
    ]

    return body.replace(
        "{imports}",
        "\n".join(
            sorted(
                filter(None, imports),
                key=lambda line: (
                    line.split()[1].split(".")[0] not in STANDARD_LIBRARY,
                    line,
                ),
            )
        ),
    )


def openapi(service: Path) -> dict[str, Any]:
    """Each service's package is called ``app``, so each is imported in its own process."""

    # On a line of its own: importing a service may log to stdout.
    code = "import json; from app.main import app; print(); print(json.dumps(app.openapi()))"
    # Route guards are built at import and refuse to exist without ZITADEL
    # settings. Nothing is called, so any value does.
    env = {name: "generate-clients" for name in ZITADEL_SETTINGS} | os.environ

    return json.loads(
        subprocess.run(
            [sys.executable, "-c", code],
            cwd=service,
            env=env,
            check=True,
            stdout=subprocess.PIPE,
            text=True,
        ).stdout.splitlines()[-1]
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument(
        "--check",
        action="store_true",
        help="fail instead of writing when a client is out of date",
    )
    check = parser.parse_args().check

    members = tomllib.loads((ROOT / "pyproject.toml").read_text())["tool"]["uv"][
        "workspace"
    ]["members"]
    stale = []

    for service in sorted(ROOT / member for member in members):
        name = service.name.removesuffix("_api").replace("-", "_")

        if not (service / "app/main.py").is_file() or not (
            (CLIENTS.parent / f"contracts/{name}_contracts.py").is_file()
            or (CLIENTS.parent / f"contracts/{name}_contracts/__init__.py").is_file()
        ):
            continue

        source = render(name, openapi(service))
        target = CLIENTS / f"{name}_client.py"

        if source is None or (target.is_file() and target.read_text() == source):
            continue

        stale.append(target.relative_to(ROOT))

        if not check:
            target.write_text(source)

    for target in stale:
        print(f"{'stale' if check else 'wrote'}: {target}")

    if check and stale:
        raise SystemExit(
            "Generated clients are out of date; run services/backend/scripts/generate_clients.py and commit the result."
        )


if __name__ == "__main__":
    main()
