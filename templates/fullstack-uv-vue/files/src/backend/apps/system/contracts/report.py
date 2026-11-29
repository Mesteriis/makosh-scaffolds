"""The health report as a background job (docs/adr/0007): the task's name, what queueing it gives back, what it reports,
and why it could not be queued or read."""

from pydantic import BaseModel

from apps.system.contracts.health import Health

# The task's name in the queue: the entry points queue it by this name, the worker runs the function registered under
# it (runtime/jobs.py). Its labels travel with each message, and the worker reads them from there: run again on an error
# (3 attempts in all) and stopped after 30 s, far below the broker's redelivery (core/jobs/broker.py).
REPORT_HEALTH = "system.report_health"
REPORT_LABELS: dict[str, bool | int] = {"retry_on_error": True, "timeout": 30}


class QueuedJob(BaseModel):
    task_id: str


class HealthReport(Health):
{{#db}}
    # The notes' count, or why there is none (the database does not answer): the report is made either way.
    notes: int | None = None
    notes_unavailable: str | None = None
{{/db}}
{{^db}}
    """The health as the worker found it when it ran the job."""
{{/db}}


class JobsUnavailableError(RuntimeError):
    """The jobs' broker cannot be reached or is not configured; the message says why."""


class JobFailedError(RuntimeError):
    """The job ran and failed after its retries; the message names the error."""


def no_result(task_id: str, lifetime: int) -> str:
    """Why a task has no result. taskiq cannot tell a task that has not finished from an expired result or an unknown
    id, so all three are named."""
    return f"no result for task {task_id}: not finished, expired (results live {lifetime} s) or unknown"
