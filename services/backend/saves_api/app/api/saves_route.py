"""Saves Route: save slots, the lease a client holds on a slot, and save versions.

No endpoint is declared yet. Each endpoint added here carries a stage marker comment above its decorators, such as `# STUB: function_name`.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/api/saves", tags=["saves-route"])
