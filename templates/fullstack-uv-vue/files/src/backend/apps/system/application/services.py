"""The health use case: the service is up and says its version."""

from apps.system.contracts.health import Health
from apps.system.domain.ports import VersionSource


def read_health(source: VersionSource) -> Health:
    return Health(status="ok", version=source.version())
