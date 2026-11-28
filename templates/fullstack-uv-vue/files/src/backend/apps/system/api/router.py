"""GET /api/v1/system/health."""

from fastapi import APIRouter

from apps.system.application.services import read_health
from apps.system.contracts.health import Health
from apps.system.infrastructure.version import SettingsVersion
from core.settings import Settings

router = APIRouter(prefix="/system", tags=["system"])


@router.get("/health")
async def health() -> Health:
    return read_health(SettingsVersion(Settings.from_env()))
