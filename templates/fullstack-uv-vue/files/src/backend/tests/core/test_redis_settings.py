"""The jobs' settings, the address of Redis, and the bounded wait for it (docs/adr/0007)."""

import asyncio
import logging
import socket
import sys
import time

import pytest

from core.jobs.connection import RedisUnreachableError, options, redis_or_stop, url, wait_for_redis
from core.jobs.settings import JobsNotConfiguredError, JobsSettings


def closed_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


@pytest.fixture
def redis_env(monkeypatch: pytest.MonkeyPatch) -> pytest.MonkeyPatch:
    for name in ("REDIS_HOST", "REDIS_PORT", "REDIS_PASSWORD", "JOBS_RESULT_TTL", "JOBS_SHUTDOWN_GRACE", "JOBS_BROKER"):
        monkeypatch.delenv(name, raising=False)
    return monkeypatch


def test_the_defaults_are_a_local_redis_without_a_password(redis_env: pytest.MonkeyPatch) -> None:
    settings = JobsSettings.from_env()
    assert (settings.host, settings.port, settings.password, settings.address) == (
        "127.0.0.1",
        6379,
        "",
        "127.0.0.1:6379",
    )
    assert (settings.result_ttl, settings.shutdown_grace, settings.broker) == (3600, 8, "redis")


def test_the_password_stays_out_of_the_address_and_the_repr(redis_env: pytest.MonkeyPatch) -> None:
    redis_env.setenv("REDIS_HOST", "redis")
    redis_env.setenv("REDIS_PORT", "6380")
    redis_env.setenv("REDIS_PASSWORD", "s3cret-value")
    settings = JobsSettings.from_env()
    assert url(settings) == "redis://redis:6380"
    assert "s3cret-value" not in repr(settings)
    chosen = options(settings)
    assert chosen.pop("retry").get_retries() == 0
    assert chosen == {"password": "s3cret-value", "socket_connect_timeout": 2.0, "socket_timeout": 5.0}


@pytest.mark.parametrize(
    ("name", "value", "rule"),
    [
        ("REDIS_PORT", "0", "REDIS_PORT must be a whole number from 1 to 65535"),
        ("REDIS_PORT", "abc", "REDIS_PORT must be a whole number from 1 to 65535"),
        ("JOBS_RESULT_TTL", "0", "JOBS_RESULT_TTL must be a whole number from 1 to 2592000"),
        ("JOBS_SHUTDOWN_GRACE", "-1", "JOBS_SHUTDOWN_GRACE must be a whole number from 0 to 3600"),
        ("JOBS_BROKER", "rabbit", 'JOBS_BROKER must be unset or "redis" (got "rabbit")'),
    ],
)
def test_wrong_settings_are_refused_with_their_rule(
    redis_env: pytest.MonkeyPatch, name: str, value: str, rule: str
) -> None:
    redis_env.setenv(name, value)
    with pytest.raises(JobsNotConfiguredError) as refused:
        JobsSettings.from_env()
    assert str(refused.value) == rule


def test_the_memory_broker_is_refused_outside_the_tests(redis_env: pytest.MonkeyPatch) -> None:
    redis_env.setenv("JOBS_BROKER", "memory")
    assert JobsSettings.from_env().broker == "memory"
    redis_env.delitem(sys.modules, "pytest")
    with pytest.raises(JobsNotConfiguredError) as refused:
        JobsSettings.from_env()
    assert str(refused.value) == (
        "JOBS_BROKER=memory is for the tests only: unset it to queue jobs in Redis at 127.0.0.1:6379"
    )


def test_the_wait_for_redis_gives_up_with_the_reason(caplog: pytest.LogCaptureFixture) -> None:
    settings = JobsSettings(port=closed_port())
    started = time.monotonic()
    with pytest.raises(RedisUnreachableError) as refused, caplog.at_level(logging.WARNING):
        asyncio.run(wait_for_redis(settings, logging.getLogger("test"), within=1.5))
    assert 1.5 <= time.monotonic() - started < 4
    assert str(refused.value) == f"redis unreachable at {settings.address} after 1.5 s (ConnectionError)"
    assert f"waiting for redis unreachable at {settings.address} (ConnectionError)" in caplog.text


def test_a_stop_ends_the_wait_for_redis() -> None:
    async def scenario() -> bool:
        stop = asyncio.Event()
        asyncio.get_running_loop().call_later(0.2, stop.set)
        return await redis_or_stop(JobsSettings(port=closed_port()), stop, logging.getLogger("test"))

    started = time.monotonic()
    assert asyncio.run(scenario()) is False
    assert time.monotonic() - started < 2
