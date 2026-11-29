"""The request id travels with each job (docs/adr/0008): the queue puts it in a label, the worker sets it, and the job's
own id, in the context of the job's log lines. A job the scheduler sends has the request id "schedule". The worker's
job metrics are counted here too."""

from typing import Any

from taskiq import TaskiqMessage, TaskiqMiddleware, TaskiqResult

from core.observability.context import adopt, request_id
from core.observability.metrics import job_done, job_received

REQUEST_ID_LABEL = "request_id"


def request_label() -> dict[str, Any]:
    """The label to queue a job with: the current request id, when there is one."""
    current = request_id()
    return {REQUEST_ID_LABEL: current} if current is not None else {}


class JobContextMiddleware(TaskiqMiddleware):
    def pre_execute(self, message: TaskiqMessage) -> TaskiqMessage:
        given = message.labels.get(REQUEST_ID_LABEL)
        adopt(
            # The scheduler sends a job with the label schedule_id (taskiq drops the task's schedule label on the way).
            request=str(given) if given else ("schedule" if "schedule_id" in message.labels else None),
            task=message.task_id,
        )
        job_received(message.task_name)
        return message

    def post_execute(self, message: TaskiqMessage, result: TaskiqResult[Any]) -> None:
        job_done(message.task_name, result.is_err, result.execution_time)
