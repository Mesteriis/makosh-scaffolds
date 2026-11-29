"""POST /api/v1/system/report queues the health report, GET /api/v1/system/report/{task_id} reads it; 503 with the
reason when the jobs' broker cannot be reached."""

import pytest
from fastapi.testclient import TestClient

import runtime.jobs  # noqa: F401  registers report_health with the process's broker
from apps.system.api.router import job_queue
from apps.system.contracts.report import HealthReport, JobsUnavailableError
from core.app import create_app


class Unreachable:
    async def report(self) -> str:
        raise JobsUnavailableError("redis unreachable at 127.0.0.1:6379 (ConnectionError)")

    async def result(self, task_id: str) -> HealthReport | None:
        raise JobsUnavailableError("redis unreachable at 127.0.0.1:6379 (ConnectionError)")


def test_a_report_is_queued_and_then_read(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_VERSION", "1.2.3")
    client = TestClient(create_app())
    queued = client.post("/api/v1/system/report")
    assert queued.status_code == 202
    assert set(queued.json()) == {"task_id"}
    read = client.get(f"/api/v1/system/report/{queued.json()['task_id']}")
    assert read.status_code == 200
    assert read.json()["version"] == "1.2.3"


def test_an_unknown_report_is_404_with_all_three_reasons() -> None:
    response = TestClient(create_app()).get("/api/v1/system/report/nope")
    assert response.status_code == 404
    assert response.json() == {
        "detail": "no result for task nope: not finished, expired (results live 3600 s) or unknown"
    }


@pytest.mark.parametrize(("method", "path"), [("post", "/api/v1/system/report"), ("get", "/api/v1/system/report/x")])
def test_without_the_broker_the_report_is_503_with_the_reason(method: str, path: str) -> None:
    app = create_app()
    app.dependency_overrides[job_queue] = Unreachable
    response = TestClient(app).request(method.upper(), path)
    assert response.status_code == 503
    assert response.json() == {"detail": "jobs unavailable: redis unreachable at 127.0.0.1:6379 (ConnectionError)"}
