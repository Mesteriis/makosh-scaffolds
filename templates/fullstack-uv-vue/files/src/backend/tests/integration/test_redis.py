"""Against Redis in a container (testcontainers, needs Docker): a job goes through Redis Streams to a worker and its
result comes back; it is acknowledged once saved; a failing one is run 3 times in all; one left by a killed worker runs again on
another; the stream is trimmed; a result expires; the health with Redis there and not. make check-integration runs it;
make check leaves it out (docs/adr/0007)."""

import asyncio
import os
import signal
import socket
import subprocess
import sys
import textwrap
import time
from collections.abc import Awaitable, Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
{{#db}}
from alembic import command
from alembic.config import Config
{{/db}}
from redis.asyncio import Redis
from taskiq import AsyncBroker
from taskiq.acks import AcknowledgeType
from taskiq.receiver import Receiver
{{#db}}
from testcontainers.community.postgres import PostgresContainer
{{/db}}
from testcontainers.community.redis import RedisContainer

from apps.system.contracts.report import HealthReport
from apps.system.infrastructure.broker import RedisBrokerProbe
from apps.system.infrastructure.jobs import BrokerJobQueue
{{#db}}
from core.db.session import dispose
{{/db}}
from core.jobs import broker as process_broker
from core.jobs.broker import STREAM_LENGTH, make
from core.jobs.settings import JobsSettings
from runtime.jobs import register

pytestmark = pytest.mark.integration
IMAGE = "redis:8.8.4-alpine"
ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def redis() -> Iterator[RedisContainer]:
    with RedisContainer(IMAGE) as container:
        yield container


@pytest.fixture
def settings(redis: RedisContainer, monkeypatch: pytest.MonkeyPatch) -> JobsSettings:
    """The container's Redis, emptied, as the process's settings: the tests' memory broker is left aside."""
    host, port = redis.get_container_host_ip(), int(redis.get_exposed_port(6379))
    monkeypatch.delenv("JOBS_BROKER", raising=False)
{{#db}}
    monkeypatch.delenv("DB_PASSWORD", raising=False)
{{/db}}
    monkeypatch.setenv("REDIS_HOST", host)
    monkeypatch.setenv("REDIS_PORT", str(port))
    redis.get_client().flushall()
    return JobsSettings.from_env()


def run[T](work: Callable[[], Awaitable[T]]) -> T:
    async def scenario() -> T:
        return await work()

    return asyncio.run(scenario())


async def worker_until(on: AsyncBroker, done: Callable[[], Awaitable[bool]], within: float = 20) -> None:
    """A worker on `on` in this loop until `done` says so, at most `within` seconds."""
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
            while not await done():  # noqa: ASYNC110
                await asyncio.sleep(0.1)
    finally:
        stop.set()
        await listening
        await on.shutdown()


async def pending(settings: JobsSettings) -> int:
    async with Redis(host=settings.host, port=settings.port) as client:
        return int((await client.xpending("taskiq", "taskiq"))["pending"])


def test_a_report_goes_through_redis_to_a_worker_and_comes_back(settings: JobsSettings) -> None:
    on = make(settings)
    register(on)

    async def scenario() -> tuple[HealthReport | None, int]:
        process_broker._broker = on
        queue = BrokerJobQueue()
        task_id = await queue.report()

        async def reported() -> bool:
            return await queue.result(task_id) is not None

        await worker_until(on, reported)
        return await queue.result(task_id), await pending(settings)

    try:
        report, unacknowledged = run(scenario)
    finally:
        process_broker._broker = None
    assert report is not None
{{#db}}
    # Without the database's settings here (its own test runs with them): degraded.
    assert report.status == "degraded"
{{/db}}
{{^db}}
    assert report.status == "ok"
{{/db}}
    assert unacknowledged == 0


def test_a_failing_job_is_run_three_times_in_all(settings: JobsSettings) -> None:
    on = make(settings)
    runs: list[int] = []

    async def fails() -> None:
        runs.append(1)
        raise LookupError("on purpose")

    failing = on.register_task(fails, task_name="tests.fails", retry_on_error=True)

    async def scenario() -> bool:
        await on.startup()
        task = await failing.kiq()

        async def failed_for_good() -> bool:
            return len(runs) == 3 and await on.result_backend.is_result_ready(task.task_id)

        await worker_until(on, failed_for_good)
        await asyncio.sleep(1)
        return (await on.result_backend.get_result(task.task_id)).is_err

    assert run(scenario) is True
    assert len(runs) == 3


SLOW_WORKER = textwrap.dedent(
    """
    import asyncio, sys
    from concurrent.futures import ThreadPoolExecutor
    from redis.asyncio import Redis
    from taskiq.acks import AcknowledgeType
    from taskiq.receiver import Receiver
    from core.jobs.broker import make
    from core.jobs.settings import JobsSettings

    settings = JobsSettings.from_env()
    on = make(settings)

    async def slow() -> str:
        async with Redis(host=settings.host, port=settings.port) as client:
            starts = await client.incr("tests:slow:starts")
        print("started", flush=True)
        if starts == 1:
            await asyncio.sleep(60)
        return "done"

    on.register_task(slow, task_name="tests.slow")
    on.is_worker_process = True
    receiver = Receiver(on, executor=ThreadPoolExecutor(2), max_async_tasks=10, ack_type=AcknowledgeType.WHEN_SAVED)
    asyncio.run(receiver.listen(asyncio.Event()))
    """
)


def test_a_job_left_by_a_killed_worker_runs_again_on_the_next_message(settings: JobsSettings) -> None:
    """taskiq-redis claims a job left unacknowledged once it has been idle long enough, and only after a read that got
    a new message: so after the idle time a new job is queued, and the left one runs with it."""
    env = {**os.environ, "PYTHONPATH": str(ROOT)}
    killed = subprocess.Popen([sys.executable, "-c", SLOW_WORKER], cwd=ROOT, env=env, stdout=subprocess.PIPE, text=True)
    try:
        on = make(settings, redeliver_after_ms=2000)

        async def slow() -> str:
            async with Redis(host=settings.host, port=settings.port) as client:
                await client.incr("tests:slow:starts")
            return "done"

        slow_task = on.register_task(slow, task_name="tests.slow")
        report = register(on)

        async def queue_slow() -> str:
            task = await slow_task.kiq()
            await on.shutdown()
            return task.task_id

        slow_id = run(queue_slow)
        assert killed.stdout is not None
        assert killed.stdout.readline().strip() == "started"
        killed.send_signal(signal.SIGKILL)
        killed.wait(timeout=10)
        assert run(lambda: pending(settings)) == 1

        async def scenario() -> tuple[int, bool]:
            await asyncio.sleep(2.5)
            await on.startup()
            await report.kiq()

            async def ran_again() -> bool:
                return await on.result_backend.is_result_ready(slow_id)

            await worker_until(on, ran_again)
            async with Redis(host=settings.host, port=settings.port) as client:
                return int(await client.get("tests:slow:starts") or 0), await pending(settings) == 0

        starts, all_acknowledged = run(scenario)
        assert starts == 2
        assert all_acknowledged
    finally:
        killed.kill()
        killed.wait()


def test_the_stream_is_trimmed_to_about_its_length(settings: JobsSettings) -> None:
    on = make(settings)

    async def nothing() -> None:
        return None

    task = on.register_task(nothing, task_name="tests.nothing")

    async def scenario() -> int:
        for _ in range(STREAM_LENGTH + 50):
            await task.kiq()
        await on.shutdown()
        async with Redis(host=settings.host, port=settings.port) as client:
            return int(await client.xlen("taskiq"))

    length = run(scenario)
    assert STREAM_LENGTH <= length <= STREAM_LENGTH + 200


def test_a_result_expires_after_its_lifetime(settings: JobsSettings) -> None:
    on = make(JobsSettings(host=settings.host, port=settings.port, result_ttl=1))
    register(on)

    async def scenario() -> tuple[bool, bool]:
        process_broker._broker = on
        queue = BrokerJobQueue()
        task_id = await queue.report()

        async def reported() -> bool:
            return await queue.result(task_id) is not None

        await worker_until(on, reported)
        await asyncio.sleep(2.5)
        return True, await queue.result(task_id) is None

    try:
        assert run(scenario) == (True, True)
    finally:
        process_broker._broker = None


def closed_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


def test_the_broker_probe_says_whether_redis_answers(settings: JobsSettings, monkeypatch: pytest.MonkeyPatch) -> None:
    assert run(RedisBrokerProbe().reachable) is True
    monkeypatch.setenv("REDIS_HOST", "127.0.0.1")
    monkeypatch.setenv("REDIS_PORT", str(closed_port()))
    started = time.monotonic()
    assert run(RedisBrokerProbe().reachable) is False
    assert time.monotonic() - started < 3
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


def test_with_the_database_the_report_counts_the_notes(settings: JobsSettings, database: None) -> None:
    on = make(settings)
    register(on)

    async def scenario() -> HealthReport | None:
        process_broker._broker = on
        try:
            queue = BrokerJobQueue()
            task_id = await queue.report()

            async def reported() -> bool:
                return await queue.result(task_id) is not None

            await worker_until(on, reported)
            return await queue.result(task_id)
        finally:
            await dispose()

    try:
        report = run(scenario)
    finally:
        process_broker._broker = None
    assert report == HealthReport(status="ok", version="0.1.0", notes=0)
{{/db}}
