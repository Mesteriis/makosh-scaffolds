"""What the system context needs from the outside world."""

from typing import Protocol
{{#jobs}}

from apps.system.contracts.report import HealthReport
{{/jobs}}


class VersionSource(Protocol):
    def version(self) -> str: ...
{{#db}}


class DatabaseProbe(Protocol):
    async def reachable(self) -> bool: ...
{{/db}}
{{#jobs}}


class BrokerProbe(Protocol):
    async def reachable(self) -> bool: ...


class JobQueue(Protocol):
    async def report(self) -> str:
        """Queues the health report and gives back its task's id; JobsUnavailableError when it cannot."""
        ...

    async def result(self, task_id: str) -> HealthReport | None:
        """The report the task gave, None while there is none; JobFailedError when the task failed."""
        ...
{{/jobs}}
