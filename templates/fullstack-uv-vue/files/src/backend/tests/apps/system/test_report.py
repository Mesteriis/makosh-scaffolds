"""The health report as a job: the use cases on a fake queue, and the queue on taskiq's in-memory broker (the tests'
JOBS_BROKER=memory), which runs the job as it is queued."""

import asyncio

import pytest

import runtime.jobs  # noqa: F401  registers report_health with the process's broker
from apps.system.application.services import check_health, queue_report, report_result
from apps.system.contracts.report import HealthReport, JobFailedError, JobsUnavailableError, no_result
from apps.system.infrastructure.jobs import BrokerJobQueue
from core.jobs.broker import broker


class Version:
    def version(self) -> str:
        return "9.9.9"


class Probe:
    def __init__(self, answers: bool) -> None:
        self.answers = answers

    async def reachable(self) -> bool:
        return self.answers


class FakeQueue:
    def __init__(self) -> None:
        self.queued = 0

    async def report(self) -> str:
        self.queued += 1
        return f"task-{self.queued}"

    async def result(self, task_id: str) -> HealthReport | None:
        return HealthReport(status="ok", version="9.9.9") if task_id == "task-1" else None


@pytest.mark.parametrize(("answers", "status"), [((True, True), "ok"), ((True, False), "degraded"), ((), "ok")])
def test_the_health_is_degraded_while_a_dependency_does_not_answer(answers: tuple[bool, ...], status: str) -> None:
    health = asyncio.run(check_health(Version(), *(Probe(answer) for answer in answers)))
    assert health.model_dump() == {"status": status, "version": "9.9.9"}


def test_the_use_cases_queue_and_read_through_the_port() -> None:
    queue = FakeQueue()
    assert asyncio.run(queue_report(queue)).model_dump() == {"task_id": "task-1"}
    assert asyncio.run(report_result(queue, "task-1")) == HealthReport(status="ok", version="9.9.9")
    assert asyncio.run(report_result(queue, "task-2")) is None


def test_the_queue_gives_the_tasks_id_and_then_its_report(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_VERSION", "1.2.3")
{{#db}}
    monkeypatch.delenv("DB_PASSWORD", raising=False)
{{/db}}

    async def scenario() -> tuple[str, HealthReport | None]:
        queue = BrokerJobQueue()
        task_id = await queue.report()
        return task_id, await queue.result(task_id)

    task_id, report = asyncio.run(scenario())
    assert len(task_id) == 32
    assert report is not None
{{#db}}
    assert report.model_dump(exclude={"notes_unavailable"}) == {"status": "degraded", "version": "1.2.3", "notes": None}
    assert (report.notes_unavailable or "").startswith("DB_PASSWORD is not set")
{{/db}}
{{^db}}
    assert report.model_dump() == {"status": "ok", "version": "1.2.3"}
{{/db}}


def test_a_task_without_a_result_reads_as_none() -> None:
    assert asyncio.run(BrokerJobQueue().result("0" * 32)) is None
    assert no_result("abc", 3600) == "no result for task abc: not finished, expired (results live 3600 s) or unknown"


def test_a_failed_task_reads_as_its_error() -> None:
    async def fails() -> None:
        raise LookupError("on purpose")

    failing = broker().register_task(fails, task_name="tests.fails")

    async def scenario() -> HealthReport | None:
        task = await failing.kiq()
        return await BrokerJobQueue().result(task.task_id)

    with pytest.raises(JobFailedError, match=r"^task [0-9a-f]{32} failed: LookupError$"):
        asyncio.run(scenario())


def test_wrong_settings_make_the_jobs_unavailable_with_the_reason(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("REDIS_PORT", "abc")
    with pytest.raises(JobsUnavailableError, match=r"^REDIS_PORT must be a whole number from 1 to 65535$"):
        asyncio.run(BrokerJobQueue().report())
