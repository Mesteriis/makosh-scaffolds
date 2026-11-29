"""A job carries the request id of its caller and its own task id in its log lines; while tracing, its span is a child
of the request's (taskiq's OpenTelemetryMiddleware, through the message's labels). On the tests' in-memory broker."""

import asyncio
import json
import logging

import pytest
from opentelemetry import trace
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from prometheus_client import REGISTRY
from taskiq import TaskiqScheduler
from taskiq.schedule_sources import LabelScheduleSource

from core.jobs.broker import make
from core.jobs.context import request_label
from core.jobs.settings import JobsSettings
from core.observability.context import bound
from core.observability.logs import configure_logging
from core.observability.settings import ObservabilitySettings


def test_a_job_logs_with_its_callers_request_id_and_its_task_id(
    capsys: pytest.CaptureFixture[str], spans: InMemorySpanExporter
) -> None:
    configure_logging(ObservabilitySettings(service="tests"))
    broker = make(JobsSettings(broker="memory"))

    async def job() -> str:
        logging.getLogger("jobs").info("job ran")
        return "done"

    task = broker.register_task(job, task_name="tests.job")

    async def scenario() -> tuple[str, int]:
        with bound(request="req-42"), trace.get_tracer("tests").start_as_current_span("request") as request:
            queued = await task.kicker().with_labels(**request_label()).kiq()
            return queued.task_id, request.get_span_context().trace_id

    task_id, request_trace = asyncio.run(scenario())
    (line,) = [json.loads(item) for item in capsys.readouterr().err.splitlines() if '"job ran"' in item]
    assert (line["request_id"], line["task_id"]) == ("req-42", task_id)
    executed = [span for span in spans.get_finished_spans() if span.name == "execute/tests.job"]
    assert len(executed) == 1 and executed[0].context.trace_id == request_trace


def test_the_worker_counts_its_jobs() -> None:
    broker = make(JobsSettings(broker="memory"))

    async def fine() -> None:
        return None

    async def broken() -> None:
        raise LookupError("on purpose")

    ok, failing = (
        broker.register_task(fine, task_name="tests.fine"),
        broker.register_task(broken, task_name="tests.broken"),
    )
    before = {
        key: count(*key)
        for key in (("received", "tests.fine"), ("succeeded", "tests.fine"), ("failed", "tests.broken"))
    }
    asyncio.run(ok.kiq())
    asyncio.run(failing.kiq())
    assert count("received", "tests.fine") == before[("received", "tests.fine")] + 1
    assert count("succeeded", "tests.fine") == before[("succeeded", "tests.fine")] + 1
    assert count("failed", "tests.broken") == before[("failed", "tests.broken")] + 1


def count(what: str, task: str) -> float:
    if what == "received":
        return REGISTRY.get_sample_value("app_jobs_received_total", {"task": task}) or 0.0
    return REGISTRY.get_sample_value("app_jobs_done_total", {"task": task, "outcome": what}) or 0.0


def test_a_scheduled_job_has_the_request_id_schedule(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging(ObservabilitySettings(service="tests"))
    broker = make(JobsSettings(broker="memory"))

    async def job() -> None:
        logging.getLogger("jobs").info("ticked")

    broker.register_task(job, task_name="tests.tick", schedule=[{"interval": 60}])

    async def tick() -> None:
        # As the scheduler sends it: from the label source, which drops the task's schedule label.
        source = LabelScheduleSource(broker)
        await source.startup()
        (scheduled,) = await source.get_schedules()
        await TaskiqScheduler(broker, [source]).on_ready(source, scheduled)

    asyncio.run(tick())
    (line,) = [json.loads(item) for item in capsys.readouterr().err.splitlines() if '"ticked"' in item]
    assert line["request_id"] == "schedule"
