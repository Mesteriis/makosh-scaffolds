"""The health use case: the service is up and says its version."""

{{#jobs}}
import asyncio

{{/jobs}}
from apps.system.contracts.health import Health
{{#jobs}}
from apps.system.contracts.report import HealthReport, QueuedJob
{{/jobs}}
{{#db}}
{{^jobs}}
from apps.system.domain.ports import DatabaseProbe, VersionSource
{{/jobs}}
{{#jobs}}
from apps.system.domain.ports import BrokerProbe, DatabaseProbe, JobQueue, VersionSource
{{/jobs}}
{{/db}}
{{^db}}
{{^jobs}}
from apps.system.domain.ports import VersionSource
{{/jobs}}
{{#jobs}}
from apps.system.domain.ports import BrokerProbe, JobQueue, VersionSource
{{/jobs}}
{{/db}}
{{#jobs}}

__all__ = ["JobQueue", "check_health", "queue_report", "read_health", "report_result"]
{{/jobs}}


def read_health(source: VersionSource) -> Health:
    return Health(status="ok", version=source.version())
{{#db}}
{{^jobs}}


async def check_health(source: VersionSource, database: DatabaseProbe) -> Health:
    """The health with the database: degraded while it does not answer, the process itself being up."""
    return Health(status="ok" if await database.reachable() else "degraded", version=source.version())
{{/jobs}}
{{/db}}
{{#jobs}}


{{#db}}
async def check_health(source: VersionSource, *dependencies: DatabaseProbe | BrokerProbe) -> Health:
    """The health with what the service depends on (the database, the jobs' broker): degraded while one of them does
    not answer, the process itself being up."""
{{/db}}
{{^db}}
async def check_health(source: VersionSource, *dependencies: BrokerProbe) -> Health:
    """The health with what the service depends on (the jobs' broker): degraded while it does not answer, the process
    itself being up."""
{{/db}}
    answers = await asyncio.gather(*(dependency.reachable() for dependency in dependencies))
    return Health(status="ok" if all(answers) else "degraded", version=source.version())


async def queue_report(queue: JobQueue) -> QueuedJob:
    """Queues the health report for the worker; only the queueing is synchronous, the report comes later."""
    return QueuedJob(task_id=await queue.report())


async def report_result(queue: JobQueue, task_id: str) -> HealthReport | None:
    return await queue.result(task_id)
{{/jobs}}
