"""Redis for the jobs: the address and the bounded timeouts every client uses, a ping, and the bounded wait a worker or
the scheduler makes for Redis when it starts (docs/adr/0007)."""

import asyncio
import contextlib
import logging
from typing import Any

from redis.asyncio import Redis
from redis.asyncio.retry import Retry
from redis.backoff import NoBackoff
from redis.exceptions import RedisError

from core.jobs.settings import JobsSettings

# A host that does not answer gives up after 2 s instead of the system's minutes; a read waits at most 5 s, above the
# broker's 2 s blocking read of the queue, which a shorter one would break.
CONNECT_TIMEOUT = 2.0
READ_TIMEOUT = 5.0
UNREACHABLE: tuple[type[BaseException], ...] = (RedisError, OSError, TimeoutError)


class RedisUnreachableError(RuntimeError):
    """Redis did not answer in time; the message says where and why."""


def url(settings: JobsSettings) -> str:
    """The address without the password, which goes to the client on its own and so to no log."""
    return f"redis://{settings.host}:{settings.port}"


def options(settings: JobsSettings) -> dict[str, Any]:
    """Each attempt is bounded and none is repeated by redis-py (its client retries 3 times with a backoff by
    default): a closed port fails at once, and the callers' own limits hold."""
    return {
        "password": settings.password or None,
        "socket_connect_timeout": CONNECT_TIMEOUT,
        "socket_timeout": READ_TIMEOUT,
        "retry": Retry(NoBackoff(), 0),
    }


def reason(settings: JobsSettings, error: BaseException) -> str:
    return f"redis unreachable at {settings.address} ({type(error).__name__})"


async def ping(settings: JobsSettings, within: float = 2.0) -> None:
    """PING within `within` seconds; raises when Redis does not answer."""
    client = Redis(host=settings.host, port=settings.port, **options(settings))
    try:
        async with asyncio.timeout(within):
            await client.ping()
    finally:
        await client.aclose()


async def wait_for_redis(settings: JobsSettings, log: logging.Logger, within: float = 30.0) -> None:
    """Pings once a second until Redis answers, at most `within` seconds; then RedisUnreachableError. A worker or the
    scheduler starts with it: Redis restarting is waited for, a wrong address fails where it shows (docs/adr/0007)."""
    loop = asyncio.get_running_loop()
    deadline = loop.time() + within
    said: float | None = None
    while True:
        try:
            await ping(settings)
            return
        except UNREACHABLE as error:
            now = loop.time()
            if now >= deadline:
                raise RedisUnreachableError(
                    f"redis unreachable at {settings.address} after {within:g} s ({type(error).__name__})"
                ) from None
            if said is None or now - said >= 10:
                log.warning("waiting for %s", reason(settings, error))
                said = now
            await asyncio.sleep(min(1.0, deadline - now))


async def redis_or_stop(settings: JobsSettings, stop: asyncio.Event, log: logging.Logger) -> bool:
    """wait_for_redis, unless `stop` is set first: True once Redis answers, False when stopped while waiting."""
    waiting = asyncio.ensure_future(wait_for_redis(settings, log))
    stopping = asyncio.ensure_future(stop.wait())
    done, _ = await asyncio.wait({waiting, stopping}, return_when=asyncio.FIRST_COMPLETED)
    stopping.cancel()
    if waiting in done:
        await waiting
        return True
    waiting.cancel()
    with contextlib.suppress(asyncio.CancelledError):
        await waiting
    return False
