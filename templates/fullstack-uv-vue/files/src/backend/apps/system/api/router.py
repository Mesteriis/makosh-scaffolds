{{^jobs}}
"""GET /api/v1/system/health."""
{{/jobs}}
{{#jobs}}
"""GET /api/v1/system/health; POST /api/v1/system/report queues the health report, GET /api/v1/system/report/{task_id}
reads it (docs/adr/0007)."""
{{/jobs}}

{{^jobs}}
from fastapi import APIRouter
{{/jobs}}
{{#jobs}}
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException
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
from apps.system.contracts.health import Health
{{#jobs}}
from apps.system.contracts.report import HealthReport, JobFailedError, JobsUnavailableError, QueuedJob, no_result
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
{{#jobs}}
from core.jobs.settings import JobsSettings
{{/jobs}}
from core.settings import Settings

router = APIRouter(prefix="/system", tags=["system"])
{{#jobs}}
UNAVAILABLE: dict[int | str, dict[str, Any]] = {
    503: {"description": "The jobs' broker is not configured or does not answer"}
}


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


@router.post("/report", status_code=202, responses=UNAVAILABLE)
async def create_report(queue: Queue) -> QueuedJob:
    """Queues the health report; 503 with the reason when the jobs' broker cannot take it."""
    try:
        return await queue_report(queue)
    except JobsUnavailableError as error:
        raise HTTPException(status_code=503, detail=f"jobs unavailable: {error}") from None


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
        raise HTTPException(status_code=503, detail=f"jobs unavailable: {error}") from None
    except JobFailedError as error:
        raise HTTPException(status_code=500, detail=str(error)) from None
    if report is None:
        raise HTTPException(status_code=404, detail=no_result(task_id, JobsSettings.from_env().result_ttl))
    return report
{{/jobs}}
