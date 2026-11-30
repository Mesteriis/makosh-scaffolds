"""The system context's API errors: the health report's (docs/adr/0007, 0009)."""

from core.errors import define

JOBS_UNAVAILABLE = define("jobs_unavailable", 503, "The job queue cannot be reached now.", retryable=True)
JOB_FAILED = define("job_failed", 500, "The job failed after its retries.", retryable=False)
# A result may yet come (the task has not finished), so trying again may help.
REPORT_NOT_FOUND = define(
    "report_not_found",
    404,
    "No result for task {task_id}: not finished, expired (results live {lifetime} s) or unknown.",
    retryable=True,
)
