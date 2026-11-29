"""The scheduler: sends each job on its schedule (runtime/jobs.py: report_health every WORKER_INTERVAL seconds) to the
queue in Redis, for the workers to run (docs/adr/0007). `python -m runtime.scheduler`.

Run one: a second scheduler sends every scheduled job twice. Starting, it waits for Redis at most 30 s, then stops with
the reason and code 1. A tick Redis does not take (a closed port, a host that does not answer within 3 s) is one warning
line, and the next tick tries again. SIGTERM or SIGINT stops it at once, code 0.
"""

import asyncio
import logging
import signal
import sys

from taskiq import ScheduledTask, ScheduleSource, TaskiqScheduler
from taskiq.cli.scheduler.args import SchedulerArgs
from taskiq.cli.scheduler.run import run_scheduler
from taskiq.exceptions import SendTaskError
from taskiq.schedule_sources import LabelScheduleSource

from core.jobs.broker import broker
from core.jobs.connection import RedisUnreachableError, reason, redis_or_stop
from core.jobs.settings import JobsNotConfiguredError, JobsSettings
{{#telemetry}}
from core.observability.setup import setup_observability, shutdown_observability
{{/telemetry}}

log = logging.getLogger("scheduler")
SEND_TIMEOUT = 3.0


class Scheduler(TaskiqScheduler):
    """taskiq's scheduler, with a tick that could not be sent said in one line instead of an unretrieved error."""

    def __init__(self, settings: JobsSettings) -> None:
        super().__init__(broker(), [LabelScheduleSource(broker())])
        self.settings = settings

    async def on_ready(self, source: ScheduleSource, task: ScheduledTask) -> None:
        try:
            await super().on_ready(source, task)
        except SendTaskError as error:
            cause = error.__cause__ or error
            log.warning(
                "tick of %s not sent: %s; the next tick tries again", task.task_name, reason(self.settings, cause)
            )


async def serve(settings: JobsSettings) -> int:
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for signum in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(signum, stop.set)
    if not await redis_or_stop(settings, stop, log):
        log.info("stopped while waiting for redis")
        return 0
    import runtime.jobs  # noqa: F401  registers the jobs, and their schedules, with the broker

    scheduling = asyncio.ensure_future(
        run_scheduler(
            SchedulerArgs(scheduler=Scheduler(settings), modules=[], send_timeout=SEND_TIMEOUT, configure_logging=False)
        )
    )
    stopping = asyncio.ensure_future(stop.wait())
    await asyncio.wait({scheduling, stopping}, return_when=asyncio.FIRST_COMPLETED)
    stopping.cancel()
    if scheduling.done():
        log.error("the scheduler stopped by itself: %r", scheduling.exception())
        return 1
    # taskiq's loop takes the cancellation as its stop: it shuts the scheduler and its sources down and returns.
    scheduling.cancel()
    await asyncio.gather(scheduling, return_exceptions=True)
    log.info("stopped")
    return 0


def main() -> None:
{{^telemetry}}
    logging.basicConfig(level=logging.INFO)
    try:
        settings = JobsSettings.from_env()
        code = asyncio.run(serve(settings))
    except (JobsNotConfiguredError, RedisUnreachableError, ValueError) as error:
        sys.exit(str(error))
{{/telemetry}}
{{#telemetry}}
    try:
        setup_observability("scheduler")
        settings = JobsSettings.from_env()
        code = asyncio.run(serve(settings))
    except (JobsNotConfiguredError, RedisUnreachableError, ValueError) as error:
        sys.exit(str(error))
    finally:
        shutdown_observability()
{{/telemetry}}
    sys.exit(code)


if __name__ == "__main__":
    main()
