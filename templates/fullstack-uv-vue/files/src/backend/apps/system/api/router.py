"""GET /api/v1/system/health."""

from fastapi import APIRouter

{{#db}}
from apps.system.application.services import check_health
{{/db}}
{{^db}}
from apps.system.application.services import read_health
{{/db}}
from apps.system.contracts.health import Health
{{#db}}
from apps.system.infrastructure.database import SqlDatabaseProbe
{{/db}}
from apps.system.infrastructure.version import SettingsVersion
from core.settings import Settings

router = APIRouter(prefix="/system", tags=["system"])


@router.get("/health")
async def health() -> Health:
{{#db}}
    return await check_health(SettingsVersion(Settings.from_env()), SqlDatabaseProbe())
{{/db}}
{{^db}}
    return read_health(SettingsVersion(Settings.from_env()))
{{/db}}
