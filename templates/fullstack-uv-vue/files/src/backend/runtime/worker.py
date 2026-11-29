{{^jobs}}
"""The background worker: every WORKER_INTERVAL seconds (default 60) it runs the system context's health use case and
logs the answer; SIGTERM or SIGINT stops it at once, between ticks. `python -m runtime.worker`."""

import asyncio
import contextlib
import logging
import math
import os
import signal
import sys

{{#db}}
from apps.notes.application.services import count_notes
from apps.notes.contracts.note import NotesUnavailableError
from apps.notes.infrastructure.repository import SqlNotesUnitOfWork
from apps.system.application.services import check_health
from apps.system.infrastructure.database import SqlDatabaseProbe
{{/db}}
{{^db}}
from apps.system.application.services import read_health
{{/db}}
from apps.system.infrastructure.version import SettingsVersion
{{#db}}
from core.db.session import dispose
{{/db}}
{{#telemetry}}
from core.observability.setup import setup_observability, shutdown_observability
{{/telemetry}}
from core.settings import Settings

log = logging.getLogger("worker")


def interval_from_env() -> float:
    rule = "WORKER_INTERVAL must be a number of seconds above 0, at most 86400"
    try:
        interval = float(os.environ.get("WORKER_INTERVAL") or 60)
    except ValueError:
        raise ValueError(rule) from None
    if not (math.isfinite(interval) and 0 < interval <= 86400):
        raise ValueError(rule)
    return interval


{{#db}}
async def tick(settings: Settings) -> None:
    health = await check_health(SettingsVersion(settings), SqlDatabaseProbe())
    try:
        async with asyncio.timeout(5):
            notes = str(await count_notes(SqlNotesUnitOfWork))
    except NotesUnavailableError as error:
        notes = f"unavailable ({error})"
    except TimeoutError:
        notes = "unavailable (no answer in 5 s)"
    log.info("health %s, version %s, notes %s", health.status, health.version, notes)
{{/db}}
{{^db}}
def tick(settings: Settings) -> None:
    health = read_health(SettingsVersion(settings))
    log.info("health %s, version %s", health.status, health.version)
{{/db}}


async def run(settings: Settings, interval: float, stop: asyncio.Event) -> int:
    """Ticks until `stop` is set and returns how many ticks ran; a stop ends the wait for the next tick at once."""
    ticks = 0
    while not stop.is_set():
{{#db}}
        await tick(settings)
{{/db}}
{{^db}}
        tick(settings)
{{/db}}
        ticks += 1
        with contextlib.suppress(TimeoutError):
            await asyncio.wait_for(stop.wait(), timeout=interval)
    return ticks


async def serve() -> None:
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for signum in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(signum, stop.set)
{{#db}}
    try:
        ticks = await run(Settings.from_env(), interval_from_env(), stop)
    finally:
        await dispose()
{{/db}}
{{^db}}
    ticks = await run(Settings.from_env(), interval_from_env(), stop)
{{/db}}
    log.info("stopped after %d ticks", ticks)


def main() -> None:
{{^telemetry}}
    logging.basicConfig(level=logging.INFO)
    try:
        asyncio.run(serve())
    except ValueError as error:
        sys.exit(str(error))
{{/telemetry}}
{{#telemetry}}
    try:
        setup_observability("worker")
        asyncio.run(serve())
    except ValueError as error:
        sys.exit(str(error))
    finally:
        shutdown_observability()
{{/telemetry}}


if __name__ == "__main__":
    main()
{{/jobs}}
{{#jobs}}
"""The background worker: runs the jobs (runtime/jobs.py) that the scheduler and the entry points queue in Redis
(docs/adr/0007). `python -m runtime.worker`.

Starting, it waits for Redis at most 30 s, then stops with the reason and code 1. SIGTERM or SIGINT stops taking tasks
and waits for the running ones at most JOBS_SHUTDOWN_GRACE seconds (8); a task still running then is left
unacknowledged, and another worker runs it again later (at least once). A lost connection to Redis stops the worker the
same way, with code 1: compose starts it again, and it waits for Redis as at the start.
"""

import asyncio
import logging
import os
import signal
import sys
from concurrent.futures import ThreadPoolExecutor

from taskiq.acks import AcknowledgeType
from taskiq.receiver import Receiver

{{#db}}
from core.db.session import dispose
{{/db}}
from core.jobs.broker import REDELIVER_AFTER_MS, broker
from core.jobs.connection import UNREACHABLE, RedisUnreachableError, redis_or_stop
from core.jobs.settings import JobsNotConfiguredError, JobsSettings
{{#telemetry}}
from core.observability.metrics import serve_metrics
from core.observability.setup import setup_observability, shutdown_observability
{{/telemetry}}

log = logging.getLogger("worker")
{{^telemetry}}
# With the grace (8 s), within compose's stop_grace_period of 15 s.
{{/telemetry}}
{{#telemetry}}
# With the grace (8 s) and the telemetry's 3 s, within compose's stop_grace_period of 20 s.
{{/telemetry}}
BROKER_SHUTDOWN = 5.0
{{#db}}
DATABASE_CLOSE = 2.0
{{/db}}


def stop_on_signals(loop: asyncio.AbstractEventLoop, stop: asyncio.Event) -> None:
    """The first SIGTERM or SIGINT stops the worker gently; a second one ends it at once with code 1."""

    def handle() -> None:
        if stop.is_set():
            log.warning("stopped again: leaving at once")
            os._exit(1)
        stop.set()

    for signum in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(signum, handle)


def serve(settings: JobsSettings, loop: asyncio.AbstractEventLoop, stop: asyncio.Event) -> int:
    """Runs the receiver until `stop` is set or Redis is lost; gives the exit code."""
    import runtime.jobs  # noqa: F401  registers the jobs with the broker

    on = broker()
    # As taskiq's own worker does: the broker starts and stops as a worker's (WORKER_STARTUP/WORKER_SHUTDOWN events).
    on.is_worker_process = True
    receiver = Receiver(
        on,
        executor=ThreadPoolExecutor(max_workers=4),
        max_async_tasks=100,
        ack_type=AcknowledgeType.WHEN_SAVED,
        wait_tasks_timeout=settings.shutdown_grace,
    )
    code = 0
    try:
        loop.run_until_complete(receiver.listen(stop))
    except BaseException as error:
        # The receiver runs in an anyio task group: a lost connection comes out wrapped in an ExceptionGroup.
        lost = lost_redis(error)
        if lost is None:
            raise
        log.error("redis connection lost at %s: %s", settings.address, type(lost).__name__)
        code = 1
        running = [task for task in asyncio.all_tasks(loop) if not task.done()]
        if running:
            loop.run_until_complete(asyncio.wait(running, timeout=settings.shutdown_grace))
    left = [task for task in asyncio.all_tasks(loop) if not task.done()]
    if left:
        # Closing the broker or the database now would let a running job finish on a closed connection, record that as
        # its result and be acknowledged: leave at once instead, the job unacknowledged in Redis.
        log.warning(
            "%d task(s) did not finish in %d s; left unacknowledged: another worker runs them again once they have"
            " been idle %d s, on the next message it reads",
            len(left),
            settings.shutdown_grace,
            REDELIVER_AFTER_MS // 1000,
        )
        return code
    try:
        loop.run_until_complete(asyncio.wait_for(on.shutdown(), BROKER_SHUTDOWN))
    except UNREACHABLE as error:
        log.warning("the broker did not close in %g s: %s", BROKER_SHUTDOWN, type(error).__name__)
{{#db}}
    try:
        loop.run_until_complete(asyncio.wait_for(dispose(), DATABASE_CLOSE))
    except (TimeoutError, OSError) as error:
        log.warning("the database's engine did not close in %g s: %s", DATABASE_CLOSE, type(error).__name__)
{{/db}}
    return code


def lost_redis(error: BaseException) -> BaseException | None:
    """The Redis error in `error`, alone or inside (nested) exception groups; None when it is something else."""
    if isinstance(error, UNREACHABLE):
        return error
    if isinstance(error, BaseExceptionGroup):
        found = [lost_redis(inner) for inner in error.exceptions]
        if found and all(found):
            return found[0]
    return None


def main() -> None:
{{^telemetry}}
    logging.basicConfig(level=logging.INFO)
{{/telemetry}}
{{#telemetry}}
    try:
        observability = setup_observability("worker")
    except ValueError as error:
        sys.exit(str(error))
    if observability.metrics_port is not None:
        serve_metrics(observability.metrics_port, observability.metrics_host)
{{/telemetry}}
    try:
        settings = JobsSettings.from_env()
    except JobsNotConfiguredError as error:
        sys.exit(str(error))
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    stop = asyncio.Event()
    stop_on_signals(loop, stop)
    try:
        if not loop.run_until_complete(redis_or_stop(settings, stop, log)):
            log.info("stopped while waiting for redis")
            sys.exit(0)
    except RedisUnreachableError as error:
        sys.exit(str(error))
    try:
        code = serve(settings, loop, stop)
    except ValueError as error:
        sys.exit(str(error))
    log.info("stopped")
{{#telemetry}}
    # The spans of the jobs that ended are sent now, at most 3 s: os._exit below runs no atexit handler.
    shutdown_observability()
{{/telemetry}}
    logging.shutdown()
    # Not asyncio.run, and no loop.close(): either would cancel a task still running, and taskiq would then record the
    # cancellation as the task's error and acknowledge it, losing the task. Leaving the process here keeps it
    # unacknowledged in Redis, for another worker to run again (docs/adr/0007).
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(code)


if __name__ == "__main__":
    main()
{{/jobs}}
