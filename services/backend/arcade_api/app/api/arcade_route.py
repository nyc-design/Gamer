"""Arcade Route: the endpoints an Arcade Agent calls to enroll its machine, get its commands and report on them.

No endpoint is declared yet. Each endpoint added here carries a stage marker comment above its decorators, such as `# STUB: function_name`.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/api/arcades", tags=["arcade-route"])
