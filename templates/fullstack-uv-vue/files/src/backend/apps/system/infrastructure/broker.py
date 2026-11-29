"""Whether the jobs' Redis answers, for the health use case; why not goes to the log, not to the answer."""

import logging

from core.jobs.connection import UNREACHABLE, ping, reason
from core.jobs.settings import JobsNotConfiguredError, JobsSettings
{{#telemetry}}
from core.observability.metrics import dependency_up
{{/telemetry}}

log = logging.getLogger(__name__)


class RedisBrokerProbe:
{{^telemetry}}
    async def reachable(self) -> bool:
{{/telemetry}}
{{#telemetry}}
    async def reachable(self) -> bool:
        up = await self._reachable()
        dependency_up("redis", up)
        return up

    async def _reachable(self) -> bool:
{{/telemetry}}
        try:
            settings = JobsSettings.from_env()
        except JobsNotConfiguredError as error:
            log.warning("the jobs' broker is not configured: %s", error)
            return False
        if settings.broker == "memory":
            # The tests' broker lives in the process: nothing to reach.
            return True
        try:
            await ping(settings)
        except UNREACHABLE as error:
            log.warning("the jobs' broker is not reachable: %s", reason(settings, error))
            return False
        return True
