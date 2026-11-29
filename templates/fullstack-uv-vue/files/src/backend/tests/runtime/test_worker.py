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
