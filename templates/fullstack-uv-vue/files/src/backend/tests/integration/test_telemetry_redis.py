"""Against Redis in a container (testcontainers, needs Docker), with tracing on: a request to the API queues the health
report, a worker runs it, and the request and the worker's run are one trace; the job's log lines carry the request's
{{^db}}
id. make check-integration runs it (docs/adr/0008).
{{/db}}
{{#db}}
id, and with the database its SQL statements are spans inside the job's. make check-integration runs it
(docs/adr/0008).
{{/db}}
"""

import asyncio
import json
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
{{#db}}
from pathlib import Path
{{/db}}

import pytest
{{#db}}
from alembic import command
from alembic.config import Config
{{/db}}
from httpx2 import ASGITransport, AsyncClient
from opentelemetry.sdk.trace import ReadableSpan
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import SpanKind
from taskiq import AsyncBroker
from taskiq.acks import AcknowledgeType
from taskiq.receiver import Receiver
{{#db}}
from testcontainers.community.postgres import PostgresContainer
{{/db}}
from testcontainers.community.redis import RedisContainer

from apps.system.contracts.report import REPORT_HEALTH
from core.app import create_app
{{#db}}
from core.db.session import dispose
{{/db}}
from core.jobs import broker as process_broker
from core.jobs.broker import make
from core.jobs.settings import JobsSettings
from core.observability.logs import configure_logging
from core.observability.settings import ObservabilitySettings
from runtime.jobs import register

pytestmark = pytest.mark.integration
IMAGE = "redis:8.8.4-alpine"
{{#db}}
ROOT = Path(__file__).resolve().parents[2]
{{/db}}


@pytest.fixture(scope="module")
def redis() -> Iterator[RedisContainer]:
    with RedisContainer(IMAGE) as container:
        yield container


@pytest.fixture
def settings(redis: RedisContainer, monkeypatch: pytest.MonkeyPatch) -> JobsSettings:
    """The container's Redis, emptied, as the process's settings: the tests' memory broker is left aside."""
    monkeypatch.delenv("JOBS_BROKER", raising=False)
    monkeypatch.setenv("REDIS_HOST", redis.get_container_host_ip())
    monkeypatch.setenv("REDIS_PORT", str(redis.get_exposed_port(6379)))
    redis.get_client().flushall()
    return JobsSettings.from_env()
{{#db}}


@pytest.fixture
def database(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    with PostgresContainer("postgres:19.0-alpine", driver=None) as container:
        monkeypatch.setenv("DB_HOST", container.get_container_host_ip())
        monkeypatch.setenv("DB_PORT", str(container.get_exposed_port(5432)))
        monkeypatch.setenv("DB_USER", container.username)
        monkeypatch.setenv("DB_PASSWORD", container.password)
        monkeypatch.setenv("DB_NAME", container.dbname)
        command.upgrade(Config(str(ROOT / "alembic.ini")), "head")
        yield
{{/db}}


async def worker_until(on: AsyncBroker, task_id: str, within: float = 20) -> None:
    """A worker on `on` in this loop until the task's result is in, at most `within` seconds."""
    on.is_worker_process = True
    stop = asyncio.Event()
    receiver = Receiver(
        on,
        executor=ThreadPoolExecutor(2),
        max_async_tasks=10,
        ack_type=AcknowledgeType.WHEN_SAVED,
        wait_tasks_timeout=5,
    )
    listening = asyncio.ensure_future(receiver.listen(stop))
    try:
        async with asyncio.timeout(within):
            # Polls Redis: the condition lives there, not in an event of this process.
            while not await on.result_backend.is_result_ready(task_id):  # noqa: ASYNC110
                await asyncio.sleep(0.1)
    finally:
        stop.set()
        await listening
        await on.shutdown()


def through_redis(settings: JobsSettings) -> tuple[str, int]:
    """POST /api/v1/system/report with a request id, then a worker until the job is done; the task id and the status."""
    on = make(settings)
    register(on)
    process_broker._broker = on

    async def scenario() -> tuple[str, int]:
        # One event loop for the API and the worker: the broker's connections belong to the loop that opened them.
        async with AsyncClient(transport=ASGITransport(app=create_app()), base_url="http://api.test") as client:
            answer = await client.post("/api/v1/system/report", headers={"X-Request-ID": "req-int-1"})
        task_id = str(answer.json()["task_id"])
        await worker_until(on, task_id)
{{#db}}
        await dispose()
{{/db}}
        return task_id, answer.status_code

    try:
        return asyncio.run(scenario())
    finally:
        process_broker._broker = None


def named(spans: InMemorySpanExporter, name: str) -> ReadableSpan:
    (span,) = [span for span in spans.get_finished_spans() if span.name == name]
    return span


def test_the_request_and_the_workers_run_are_one_trace(
    settings: JobsSettings, spans: InMemorySpanExporter, capsys: pytest.CaptureFixture[str]
) -> None:
    configure_logging(ObservabilitySettings(service="tests"))
    task_id, status = through_redis(settings)
    assert status == 202
    request = named(spans, "POST /api/v1/system/report")
    executed = named(spans, "execute/" + REPORT_HEALTH)
    assert request.kind == SpanKind.SERVER
    assert executed.context.trace_id == request.context.trace_id
    lines = [json.loads(line) for line in capsys.readouterr().err.splitlines() if '"report: health' in line]
    assert [(line["request_id"], line["task_id"]) for line in lines] == [("req-int-1", task_id)]
{{#db}}


def test_the_jobs_sql_statements_are_spans_inside_its_own(
    settings: JobsSettings, database: None, spans: InMemorySpanExporter
) -> None:
    through_redis(settings)
    executed = named(spans, "execute/" + REPORT_HEALTH)
    finished = spans.get_finished_spans()
    parents = {span.context.span_id: span.parent.span_id if span.parent else None for span in finished}
    statements = [span for span in finished if span.attributes and span.attributes.get("db.system") == "postgresql"]
    assert "SELECT" in {span.name for span in statements}
    assert all(inside(span.context.span_id, executed.context.span_id, parents) for span in statements)


def inside(span_id: int, ancestor_id: int, parents: dict[int, int | None]) -> bool:
    """Whether the span is the ancestor's descendant, following the parents."""
    parent = parents.get(span_id)
    while parent is not None:
        if parent == ancestor_id:
            return True
        parent = parents.get(parent)
    return False
{{/db}}
