# gamer_shared/http/files.py

"""Routes that take or return a file, and what their generated client methods use.

A route that takes a file is one multipart request. The file is an ``UploadFile``,
and the route's request model travels beside it as JSON in the form field
``request``::

    @router.post("/captures")
    async def create_capture(
        body: Annotated[CreateCaptureRequest, JsonPart(CreateCaptureRequest)],
        file: UploadFile,
    ) -> CreateCaptureResponse: ...

A route that returns a file declares it with ``FILE_RESPONSE`` and returns a
Starlette response that carries the bytes::

    @router.get("/versions/{version_id}/export", **FILE_RESPONSE)
    async def export_version(version_id: str) -> Response: ...

The client generator reads both from the OpenAPI schema. The method of the first
route takes ``body`` and ``file: FilePart``. The method of the second is an async
context manager that yields the ``httpx.Response`` before its body is read.
"""

from dataclasses import dataclass
from typing import IO, Any

from fastapi import Depends, Form, Response
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, ValidationError

# The form field that holds a multipart route's request model as JSON.
JSON_PART_FIELD = "request"

# The key in the form field's schema that names the request model, which the client generator reads.
JSON_PART_MODEL_KEY = "x-gamer-json-part"

FILE_MEDIA_TYPE = "application/octet-stream"

# Keyword arguments of a route decorator for a route that returns a file.
# Without them the OpenAPI schema does not say that the route answers with bytes.
FILE_RESPONSE: dict[str, Any] = {
    "response_class": Response,
    "responses": {
        200: {
            "description": "The file's bytes.",
            "content": {
                FILE_MEDIA_TYPE: {"schema": {"type": "string", "format": "binary"}}
            },
        }
    },
}


@dataclass(frozen=True, slots=True)
class FilePart:
    """A file a generated client method sends in a multipart request."""

    # The file's name, which the called route can read, such as 'save.sram'.
    name: str
    # The file's bytes, or an open binary file, which is read as it is sent.
    content: bytes | IO[bytes]
    media_type: str = FILE_MEDIA_TYPE

    def as_httpx(self) -> tuple[str, bytes | IO[bytes], str]:
        """Returns the file in the form httpx takes as one entry of ``files=``."""

        return self.name, self.content, self.media_type


def JsonPart(model: type[BaseModel]) -> Any:
    """Named like FastAPI's ``Form`` and ``Depends``, because a route uses it the same way.

    Returns the dependency that reads ``model`` from the JSON in the multipart form field ``request``.

    ``model`` is the route's request model. JSON that does not fit the model answers 422, as a JSON body would.
    """

    async def parse(
        request: str = Form(
            alias=JSON_PART_FIELD,
            description=f"`{model.__name__}` as JSON.",
            json_schema_extra={JSON_PART_MODEL_KEY: model.__name__},
        ),
    ) -> BaseModel:
        try:
            return model.model_validate_json(request)

        except ValidationError as error:
            raise RequestValidationError(
                [
                    detail | {"loc": ("body", JSON_PART_FIELD, *detail["loc"])}
                    for detail in error.errors(include_url=False, include_context=False)
                ]
            ) from error

    return Depends(parse)
