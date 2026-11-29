"""The health use case: the service is up and says its version."""

from apps.system.contracts.health import Health
{{#db}}
from apps.system.domain.ports import DatabaseProbe, VersionSource
{{/db}}
{{^db}}
from apps.system.domain.ports import VersionSource
{{/db}}


def read_health(source: VersionSource) -> Health:
    return Health(status="ok", version=source.version())
{{#db}}


async def check_health(source: VersionSource, database: DatabaseProbe) -> Health:
    """The health with the database: degraded while it does not answer, the process itself being up."""
    return Health(status="ok" if await database.reachable() else "degraded", version=source.version())
{{/db}}
