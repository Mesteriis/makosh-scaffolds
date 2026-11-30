{{^contract}}
"""POST /api/v1/system/report queues the health report, GET /api/v1/system/report/{task_id} reads it; 503 when the
jobs' broker cannot be reached, 500 when the job failed, each with a fixed text: the reason goes to the log."""

import logging
from collections.abc import Iterator

{{/contract}}
{{#contract}}
"""POST /api/v1/system/report queues the health report, GET /api/v1/system/report/{task_id} reads it; its errors are
tests/apps/system/test_report_errors.py's."""

{{/contract}}
import pytest
from fastapi.testclient import TestClient

import runtime.jobs  # noqa: F401  registers report_health with the process's broker
{{^contract}}
from apps.system.api.router import job_queue
from apps.system.contracts.report import HealthReport, JobFailedError, JobsUnavailableError
{{/contract}}
from core.app import create_app
{{^contract}}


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
{{/contract}}


def test_a_report_is_queued_and_then_read(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_VERSION", "1.2.3")
    client = TestClient(create_app())
    queued = client.post("/api/v1/system/report")
    assert queued.status_code == 202
    assert set(queued.json()) == {"task_id"}
    read = client.get(f"/api/v1/system/report/{queued.json()['task_id']}")
    assert read.status_code == 200
    assert read.json()["version"] == "1.2.3"
{{^contract}}


def test_an_unknown_report_is_404_with_all_three_reasons() -> None:
    response = TestClient(create_app()).get("/api/v1/system/report/nope")
    assert response.status_code == 404
    assert response.json() == {
        "detail": "no result for task nope: not finished, expired (results live 3600 s) or unknown"
    }
{{/contract}}
{{^contract}}


@pytest.mark.parametrize(("method", "path"), [("post", "/api/v1/system/report"), ("get", "/api/v1/system/report/x")])
def test_without_the_broker_the_report_is_503_with_a_fixed_text(
    method: str, path: str, api_log: pytest.LogCaptureFixture
) -> None:
    """No address or exception reaches the client; the log has them."""
    app = create_app()
    app.dependency_overrides[job_queue] = Unreachable
    response = TestClient(app).request(method.upper(), path)
    assert response.status_code == 503
    assert response.json() == {"detail": "The job queue cannot be reached now."}
    assert "redis unreachable at 127.0.0.1:6379 (ConnectionError)" in api_log.text
{{/contract}}
{{^contract}}


def test_a_failed_job_is_500_with_a_fixed_text(api_log: pytest.LogCaptureFixture) -> None:
    app = create_app()
    app.dependency_overrides[job_queue] = Failed
    response = TestClient(app).get("/api/v1/system/report/abc")
    assert response.status_code == 500
    assert response.json() == {"detail": "The job failed after its retries."}
    assert "task abc failed: LookupError" in api_log.text
{{/contract}}
