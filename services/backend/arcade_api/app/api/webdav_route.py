"""WebDAV Route of the Arcade API: The file tree of one session, which rclone mounts on the arcade. Reads answer with a redirect to a download link, and writes to the save folder become save uploads. It is the one route whose paths do not follow docs/api-conventions.md.

Every endpoint is a stub that answers 501. Its contracts are typed but have no fields yet, and it has no auth dependency yet.
"""

from fastapi import APIRouter, HTTPException, Response

router = APIRouter(prefix="/api", tags=["webdav-route"])


# STUB: list_webdav_path
@router.api_route(
    "/webdav/{session_id}/{path:path}", methods=["PROPFIND"], include_in_schema=False
)
async def list_webdav_path(session_id: str, path: str) -> Response:
    """Stub for `PROPFIND /webdav/{session_id}/{path}`.

    rclone through WebDAV: WebDAV PROPFIND
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: read_webdav_file
@router.api_route(
    "/webdav/{session_id}/{path:path}", methods=["GET"], include_in_schema=False
)
async def read_webdav_file(session_id: str, path: str) -> Response:
    """Stub for `GET /webdav/{session_id}/{path}`.

    rclone through WebDAV: WebDAV read files
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: stat_webdav_file
@router.api_route(
    "/webdav/{session_id}/{path:path}", methods=["HEAD"], include_in_schema=False
)
async def stat_webdav_file(session_id: str, path: str) -> Response:
    """Stub for `HEAD /webdav/{session_id}/{path}`.

    rclone through WebDAV: WebDAV read the size and modification time of a file without its content
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: write_webdav_file
@router.api_route(
    "/webdav/{session_id}/{path:path}", methods=["PUT"], include_in_schema=False
)
async def write_webdav_file(session_id: str, path: str) -> Response:
    """Stub for `PUT /webdav/{session_id}/{path}`.

    rclone through WebDAV: WebDAV write files
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: move_webdav_path
@router.api_route(
    "/webdav/{session_id}/{path:path}", methods=["MOVE"], include_in_schema=False
)
async def move_webdav_path(session_id: str, path: str) -> Response:
    """Stub for `MOVE /webdav/{session_id}/{path}`.

    rclone through WebDAV: WebDAV rename files in save folders
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: delete_webdav_path
@router.api_route(
    "/webdav/{session_id}/{path:path}", methods=["DELETE"], include_in_schema=False
)
async def delete_webdav_path(session_id: str, path: str) -> Response:
    """Stub for `DELETE /webdav/{session_id}/{path}`.

    rclone through WebDAV: WebDAV delete files in save folders
    """
    raise HTTPException(status_code=501, detail="Not implemented")


# STUB: create_webdav_folder
@router.api_route(
    "/webdav/{session_id}/{path:path}", methods=["MKCOL"], include_in_schema=False
)
async def create_webdav_folder(session_id: str, path: str) -> Response:
    """Stub for `MKCOL /webdav/{session_id}/{path}`.

    rclone through WebDAV: WebDAV create folders in save folders
    """
    raise HTTPException(status_code=501, detail="Not implemented")
