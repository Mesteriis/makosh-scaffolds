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
    logging.basicConfig(level=logging.INFO)
    try:
        asyncio.run(serve())
    except ValueError as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
