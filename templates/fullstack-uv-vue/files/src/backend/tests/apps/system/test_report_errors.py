"""The health report's errors (docs/adr/0009): jobs_unavailable, report_not_found and job_failed, each a fixed text
for the client, the reason in the log."""

import logging
from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient

import runtime.jobs  # noqa: F401  registers report_health with the process's broker
from apps.system.api.router import job_queue
from apps.system.contracts.report import HealthReport, JobFailedError, JobsUnavailableError
from core.app import create_app


@pytest.fixture
def api_log(caplog: pytest.LogCaptureFixture) -> Iterator[pytest.LogCaptureFixture]:
    """The API's log lines. caplog listens on the "api" logger itself: a setup of the logging may replace the root's
    handlers, caplog's among them."""
    logger = logging.getLogger("api")
    logger.addHandler(caplog.handler)
    yield caplog
    logger.removeHandler(caplog.handler)


class Unreachable:
    async def report(self) -> str:
        raise JobsUnavailableError("redis unreachable at 127.0.0.1:6379 (ConnectionError)")

    async def result(self, task_id: str) -> HealthReport | None:
        raise JobsUnavailableError("redis unreachable at 127.0.0.1:6379 (ConnectionError)")


class Failed:
    async def report(self) -> str:
        return "0" * 32

    async def result(self, task_id: str) -> HealthReport | None:
        raise JobFailedError(f"task {task_id} failed: LookupError")


def answered(method: str, path: str, queue: type | None = None) -> tuple[int, dict[str, Any]]:
    app = create_app()
    if queue is not None:
        app.dependency_overrides[job_queue] = queue
    answer = TestClient(app).request(method.upper(), path)
    body = answer.json()
    body.pop("request_id", None)
    return answer.status_code, body


@pytest.mark.parametrize(("method", "path"), [("post", "/api/v1/system/report"), ("get", "/api/v1/system/report/x")])
def test_without_the_broker_the_report_answers_jobs_unavailable(
    method: str, path: str, api_log: pytest.LogCaptureFixture
) -> None:
    assert answered(method, path, Unreachable) == (
        503,
        {"code": "jobs_unavailable", "message": "The job queue cannot be reached now.", "retryable": True},
    )
    assert "jobs_unavailable: redis unreachable at 127.0.0.1:6379 (ConnectionError)" in api_log.text


def test_an_unknown_report_answers_report_not_found_with_all_three_reasons() -> None:
    assert answered("get", "/api/v1/system/report/nope") == (
        404,
        {
            "code": "report_not_found",
            "message": "No result for task nope: not finished, expired (results live 3600 s) or unknown.",
            "retryable": True,
        },
    )


def test_a_failed_job_answers_job_failed(api_log: pytest.LogCaptureFixture) -> None:
    assert answered("get", "/api/v1/system/report/abc", Failed) == (
        500,
        {"code": "job_failed", "message": "The job failed after its retries.", "retryable": False},
    )
    assert "job_failed: task abc failed: LookupError" in api_log.text
