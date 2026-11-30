{{^jobs}}
"""GET /api/v1/system/health."""
{{/jobs}}
{{#jobs}}
{{^contract}}
"""GET /api/v1/system/health; POST /api/v1/system/report queues the health report, GET /api/v1/system/report/{task_id}
reads it (docs/adr/0007). An error answers with a fixed text: the reason (an address, an exception) goes to the log."""
{{/contract}}
{{#contract}}
"""GET /api/v1/system/health; POST /api/v1/system/report queues the health report, GET /api/v1/system/report/{task_id}
reads it (docs/adr/0007). Its errors are ApiError answers (docs/adr/0009)."""
{{/contract}}
{{/jobs}}

{{^jobs}}
from fastapi import APIRouter
{{/jobs}}
{{#jobs}}
{{^contract}}
import logging
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException
{{/contract}}
{{#contract}}
from typing import Annotated

from fastapi import APIRouter, Depends
{{/contract}}
{{/jobs}}

{{#db}}
{{^jobs}}
from apps.system.application.services import check_health
{{/jobs}}
{{/db}}
{{^db}}
{{^jobs}}
from apps.system.application.services import read_health
{{/jobs}}
{{/db}}
{{#jobs}}
from apps.system.application.services import JobQueue, check_health, queue_report, report_result
{{/jobs}}
{{#contract}}
{{#jobs}}
from apps.system.contracts.errors import JOB_FAILED, JOBS_UNAVAILABLE, REPORT_NOT_FOUND
{{/jobs}}
{{/contract}}
from apps.system.contracts.health import Health
{{#jobs}}
{{^contract}}
from apps.system.contracts.report import HealthReport, JobFailedError, JobsUnavailableError, QueuedJob, no_result
{{/contract}}
{{#contract}}
from apps.system.contracts.report import HealthReport, QueuedJob, ReportNotFoundError
{{/contract}}
{{/jobs}}
{{#db}}
{{^jobs}}
from apps.system.infrastructure.database import SqlDatabaseProbe
{{/jobs}}
{{/db}}
{{#jobs}}
from apps.system.infrastructure.jobs import BrokerJobQueue
from apps.system.infrastructure.probes import dependencies
{{/jobs}}
from apps.system.infrastructure.version import SettingsVersion
{{#contract}}
{{#jobs}}
from core.errors.http import errors
{{/jobs}}
{{/contract}}
{{#jobs}}
from core.jobs.settings import JobsSettings
{{/jobs}}
from core.settings import Settings

router = APIRouter(prefix="/system", tags=["system"])
{{#jobs}}
{{^contract}}
log = logging.getLogger("api.system")
UNAVAILABLE_TEXT = "The job queue cannot be reached now."
UNAVAILABLE: dict[int | str, dict[str, Any]] = {
    503: {"description": "The jobs' broker is not configured or does not answer"}
}
{{/contract}}


def job_queue() -> JobQueue:
    """The queue the routes use; tests put a fake in its place (app.dependency_overrides)."""
    return BrokerJobQueue()


Queue = Annotated[JobQueue, Depends(job_queue)]
{{/jobs}}


@router.get("/health")
async def health() -> Health:
{{^jobs}}
{{#db}}
    return await check_health(SettingsVersion(Settings.from_env()), SqlDatabaseProbe())
{{/db}}
{{^db}}
    return read_health(SettingsVersion(Settings.from_env()))
{{/db}}
{{/jobs}}
{{#jobs}}
    return await check_health(SettingsVersion(Settings.from_env()), *dependencies())


{{^contract}}
@router.post("/report", status_code=202, responses=UNAVAILABLE)
async def create_report(queue: Queue) -> QueuedJob:
    """Queues the health report; 503 when the jobs' broker cannot take it."""
    try:
        return await queue_report(queue)
    except JobsUnavailableError as error:
        log.warning("jobs unavailable: %s", error)
        raise HTTPException(status_code=503, detail=UNAVAILABLE_TEXT) from None


@router.get(
    "/report/{task_id}",
    responses={
        **UNAVAILABLE,
        404: {"description": "No result: the task has not finished, its result expired, or the id is unknown"},
        500: {"description": "The task failed after its retries"},
    },
)
async def read_report(task_id: str, queue: Queue) -> HealthReport:
    try:
        report = await report_result(queue, task_id)
    except JobsUnavailableError as error:
        log.warning("jobs unavailable: %s", error)
        raise HTTPException(status_code=503, detail=UNAVAILABLE_TEXT) from None
    except JobFailedError as error:
        log.warning("%s", error)
        raise HTTPException(status_code=500, detail="The job failed after its retries.") from None
    if report is None:
        raise HTTPException(status_code=404, detail=no_result(task_id, JobsSettings.from_env().result_ttl))
    return report
{{/contract}}
{{#contract}}
@router.post("/report", status_code=202, responses=errors(JOBS_UNAVAILABLE))
async def create_report(queue: Queue) -> QueuedJob:
    """Queues the health report."""
    return await queue_report(queue)


@router.get("/report/{task_id}", responses=errors(JOBS_UNAVAILABLE, REPORT_NOT_FOUND, JOB_FAILED))
async def read_report(task_id: str, queue: Queue) -> HealthReport:
    report = await report_result(queue, task_id)
    if report is None:
        raise ReportNotFoundError(task_id=task_id, lifetime=JobsSettings.from_env().result_ttl)
    return report
{{/contract}}
{{/jobs}}
