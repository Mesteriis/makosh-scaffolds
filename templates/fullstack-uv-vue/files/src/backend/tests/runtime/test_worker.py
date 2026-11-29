{{^jobs}}
import asyncio
import logging
import os
import signal

import pytest

from core.settings import Settings
from runtime.worker import interval_from_env, run, serve
{{#db}}


@pytest.fixture(autouse=True)
def no_database(monkeypatch: pytest.MonkeyPatch) -> None:
    """make check runs without a database: the ticks find none and say so."""
    monkeypatch.delenv("DB_PASSWORD", raising=False)
{{/db}}


def test_the_worker_ticks_until_it_is_stopped(caplog: pytest.LogCaptureFixture) -> None:
    async def scenario() -> int:
        stop = asyncio.Event()
        asyncio.get_running_loop().call_later(0.05, stop.set)
        return await run(Settings(version="1.2.3"), 0.01, stop)

    with caplog.at_level(logging.INFO, logger="worker"):
        ticks = asyncio.run(scenario())
    assert ticks >= 2
{{#db}}
    assert "health degraded, version 1.2.3, notes unavailable (DB_PASSWORD is not set" in caplog.text
{{/db}}
{{^db}}
    assert "health ok, version 1.2.3" in caplog.text
{{/db}}


def test_a_stop_ends_the_wait_for_the_next_tick() -> None:
    async def scenario() -> int:
        stop = asyncio.Event()
        asyncio.get_running_loop().call_later(0.05, stop.set)
        return await asyncio.wait_for(run(Settings(), 3600, stop), timeout=5)

    assert asyncio.run(scenario()) == 1


@pytest.mark.parametrize("value", ["0", "-1", "nan", "86401", "abc"])
def test_the_interval_is_checked(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    monkeypatch.setenv("WORKER_INTERVAL", value)
    with pytest.raises(ValueError, match="WORKER_INTERVAL"):
        interval_from_env()


def test_sigterm_stops_the_serving_worker(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("WORKER_INTERVAL", "3600")

    async def scenario() -> None:
        asyncio.get_running_loop().call_later(0.1, os.kill, os.getpid(), signal.SIGTERM)
        await asyncio.wait_for(serve(), timeout=5)

    asyncio.run(scenario())
{{/jobs}}
{{#jobs}}
"""The worker as a process: it refuses the tests' broker outside them, and a stop while it waits for Redis ends it with
0. Running the jobs against Redis is make check-integration's (tests/integration/test_redis.py)."""

import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

from redis.exceptions import ConnectionError as RedisConnectionError

from runtime.worker import lost_redis

ROOT = Path(__file__).resolve().parents[2]


def closed_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


def environment(**values: str) -> dict[str, str]:
    env = {name: value for name, value in os.environ.items() if name != "JOBS_BROKER"}
    env.update(values)
    return env


def test_the_memory_broker_is_refused_outside_the_tests() -> None:
    done = subprocess.run(
        [sys.executable, "-m", "runtime.worker"],
        check=False,
        cwd=ROOT,
        env=environment(JOBS_BROKER="memory"),
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert done.returncode == 1
    assert done.stderr.strip().endswith(
        "JOBS_BROKER=memory is for the tests only: unset it to queue jobs in Redis at 127.0.0.1:6379"
    )


def test_a_lost_connection_is_found_inside_the_task_groups_exception_group() -> None:
    lost = RedisConnectionError("Connection closed by server.")
    assert lost_redis(lost) is lost
    assert lost_redis(ExceptionGroup("unhandled errors in a TaskGroup", [lost])) is lost
    assert lost_redis(ExceptionGroup("outer", [ExceptionGroup("inner", [lost])])) is lost
    assert lost_redis(ExceptionGroup("mixed", [lost, KeyError("x")])) is None
    assert lost_redis(KeyError("x")) is None


def test_sigterm_while_waiting_for_redis_stops_it_with_0() -> None:
    worker = subprocess.Popen(
        [sys.executable, "-m", "runtime.worker"],
        cwd=ROOT,
        env=environment(REDIS_PORT=str(closed_port())),
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        assert worker.stderr is not None
        assert "waiting for redis unreachable at" in worker.stderr.readline()
        stopped = time.monotonic()
        worker.send_signal(signal.SIGTERM)
        assert worker.wait(timeout=5) == 0
        assert time.monotonic() - stopped < 3
        assert "stopped while waiting for redis" in worker.stderr.read()
    finally:
        worker.kill()
        worker.wait()
{{/jobs}}
