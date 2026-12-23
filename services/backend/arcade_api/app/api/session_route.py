"""Session Route: starting, following and stopping sessions, for users through the Client API.

No endpoint is declared yet. Each endpoint added here carries a stage marker comment above its decorators, such as `# STUB: function_name`.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/api/sessions", tags=["session-route"])
