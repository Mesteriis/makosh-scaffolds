"""The job queue on the jobs' broker (docs/adr/0007). It queues report_health by its name: the task itself joins the
system and notes contexts, so it lives in runtime/jobs.py, which the contexts may not import. Queueing and reading give
up after 3 s; a Redis that does not answer, or settings that are wrong, become JobsUnavailableError with the reason."""

import asyncio
from typing import Any

from taskiq import AsyncTaskiqTask
from taskiq.exceptions import TaskiqError
from taskiq.kicker import AsyncKicker
from taskiq_redis.exceptions import ResultIsMissingError

from apps.system.contracts.report import (
    REPORT_HEALTH,
    REPORT_LABELS,
    HealthReport,
    JobFailedError,
    JobsUnavailableError,
)
from core.jobs.broker import broker
from core.jobs.connection import UNREACHABLE, reason
{{#telemetry}}
from core.jobs.context import request_label
{{/telemetry}}
from core.jobs.settings import JobsNotConfiguredError, JobsSettings

WITHIN = 3.0
FAILURES: tuple[type[BaseException], ...] = (TaskiqError, *UNREACHABLE)


class BrokerJobQueue:
    async def report(self) -> str:
        settings = self._settings()
        try:
            async with asyncio.timeout(WITHIN):
                task: AsyncTaskiqTask[Any] = await AsyncKicker(
{{^telemetry}}
                    task_name=REPORT_HEALTH, broker=broker(), labels=dict(REPORT_LABELS)
{{/telemetry}}
{{#telemetry}}
                    task_name=REPORT_HEALTH, broker=broker(), labels={**REPORT_LABELS, **request_label()}
{{/telemetry}}
                ).kiq()
        except FAILURES as error:
            raise JobsUnavailableError(reason(settings, error.__cause__ or error)) from None
        return task.task_id

    async def result(self, task_id: str) -> HealthReport | None:
        settings = self._settings()
        backend = broker().result_backend
        try:
            async with asyncio.timeout(WITHIN):
                if not await backend.is_result_ready(task_id):
                    return None
                result = await backend.get_result(task_id)
        except ResultIsMissingError:
            # Ready a moment ago, expired since: as if it were not there.
            return None
        except FAILURES as error:
            raise JobsUnavailableError(reason(settings, error.__cause__ or error)) from None
        if result.is_err:
            raise JobFailedError(f"task {task_id} failed: {type(result.error).__name__}")
        return HealthReport.model_validate(result.return_value)

    @staticmethod
    def _settings() -> JobsSettings:
        try:
            return JobsSettings.from_env()
        except JobsNotConfiguredError as error:
            raise JobsUnavailableError(str(error)) from None
