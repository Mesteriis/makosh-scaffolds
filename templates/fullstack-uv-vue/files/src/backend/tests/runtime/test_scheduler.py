"""The scheduler: a tick Redis does not take is one warning line; a stop while it waits for Redis ends it with 0."""

import asyncio
import logging
import os
import signal
import socket
import time
from datetime import timedelta

import pytest
from taskiq import ScheduledTask, TaskiqScheduler
from taskiq.exceptions import SendTaskError
from taskiq.schedule_sources import LabelScheduleSource

from core.jobs.settings import JobsSettings
from runtime import scheduler


def closed_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


def test_a_tick_that_is_not_sent_is_one_warning(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    async def refused(*_: object) -> None:
        raise SendTaskError from ConnectionRefusedError()

    monkeypatch.setattr(TaskiqScheduler, "on_ready", refused)
    settings = JobsSettings(port=6390)
    tick = ScheduledTask(
        task_name="system.report_health", labels={}, args=[], kwargs={}, interval=timedelta(seconds=60)
    )
    with caplog.at_level(logging.WARNING, logger="scheduler"):
        on = scheduler.Scheduler(settings)
        asyncio.run(on.on_ready(LabelScheduleSource(on.broker), tick))
    assert caplog.messages == [
        (
            "tick of system.report_health not sent: redis unreachable at 127.0.0.1:6390 (ConnectionRefusedError);"
            " the next tick tries again"
        )
    ]


def test_sigterm_while_waiting_for_redis_stops_it_with_0(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("REDIS_PORT", str(closed_port()))

    async def scenario() -> int:
        asyncio.get_running_loop().call_later(0.3, os.kill, os.getpid(), signal.SIGTERM)
        return await asyncio.wait_for(scheduler.serve(JobsSettings.from_env()), timeout=5)

    started = time.monotonic()
    assert asyncio.run(scenario()) == 0
    assert time.monotonic() - started < 3
