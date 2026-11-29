"""The root router: /api/v1 and the bounded contexts under it."""

from fastapi import APIRouter

{{#db}}
from apps.notes.api.router import router as notes
{{/db}}
from apps.system.api.router import router as system

router = APIRouter(prefix="/api/v1")
router.include_router(system)
{{#db}}
router.include_router(notes)
{{/db}}
