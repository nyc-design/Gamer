"""Files Route: files across storage providers, and presigned URLs.

No endpoint is declared yet. Each endpoint added here carries a stage marker comment above its decorators, such as `# STUB: function_name`.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/api/files", tags=["files-route"])
