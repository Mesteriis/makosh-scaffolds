"""What the health checks: everything the service depends on, as this project has it."""

{{#db}}
from apps.system.domain.ports import BrokerProbe, DatabaseProbe
{{/db}}
{{^db}}
from apps.system.domain.ports import BrokerProbe
{{/db}}
from apps.system.infrastructure.broker import RedisBrokerProbe
{{#db}}
from apps.system.infrastructure.database import SqlDatabaseProbe
{{/db}}


{{#db}}
def dependencies() -> list[DatabaseProbe | BrokerProbe]:
    return [SqlDatabaseProbe(), RedisBrokerProbe()]
{{/db}}
{{^db}}
def dependencies() -> list[BrokerProbe]:
    return [RedisBrokerProbe()]
{{/db}}
