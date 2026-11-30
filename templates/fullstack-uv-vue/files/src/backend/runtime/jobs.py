{{#db}}
"""The jobs the worker runs and the scheduler sends (docs/adr/0007). report_health reports the service's health and the
notes' count: every WORKER_INTERVAL seconds, from the scheduler, and whenever an entry point queues it by its name. It
joins the system and notes contexts, so it lives here, where they meet; importing this module registers it with the
process's broker."""
{{/db}}
{{^db}}
"""The jobs the worker runs and the scheduler sends (docs/adr/0007). report_health reports the service's health: every
WORKER_INTERVAL seconds, from the scheduler, and whenever an entry point queues it by its name; importing this module
registers it with the process's broker."""
{{/db}}

{{#db}}
import asyncio
{{/db}}
import logging
import math
import os
from collections.abc import Coroutine
from datetime import timedelta
from typing import Any

from taskiq import AsyncBroker, AsyncTaskiqDecoratedTask

{{#db}}
from apps.notes.application.services import count_notes
from apps.notes.contracts.note import NotesUnavailableError
from apps.notes.infrastructure.repository import SqlNotesUnitOfWork
{{/db}}
from apps.system.application.services import check_health
from apps.system.contracts.report import REPORT_HEALTH, REPORT_LABELS, HealthReport
from apps.system.infrastructure.probes import dependencies
from apps.system.infrastructure.version import SettingsVersion
from core.jobs.broker import broker
from core.settings import Settings

log = logging.getLogger("jobs")


def interval_from_env() -> float:
    rule = "WORKER_INTERVAL must be a number of seconds from 1 to 86400"
    try:
        interval = float(os.environ.get("WORKER_INTERVAL") or 60)
    except ValueError:
        raise ValueError(rule) from None
    if not (math.isfinite(interval) and 1 <= interval <= 86400):
        raise ValueError(rule)
    return interval


async def report_health() -> dict[str, Any]:
    settings = Settings.from_env()
    health = await check_health(SettingsVersion(settings), *dependencies())
{{#db}}
    try:
        async with asyncio.timeout(5):
            report = HealthReport(**health.model_dump(), notes=await count_notes(SqlNotesUnitOfWork))
    except NotesUnavailableError as error:
        # The report is read through the API: a fixed text there, why in the log.
        log.warning("notes unavailable: %s", error)
        report = HealthReport(**health.model_dump(), notes_unavailable="the notes cannot be reached now")
    except TimeoutError:
        report = HealthReport(**health.model_dump(), notes_unavailable="no answer in 5 s")
    notes = report.notes if report.notes is not None else f"unavailable ({report.notes_unavailable})"
    log.info("report: health %s, version %s, notes %s", report.status, report.version, notes)
{{/db}}
{{^db}}
    report = HealthReport(**health.model_dump())
    log.info("report: health %s, version %s", report.status, report.version)
{{/db}}
    return report.model_dump()


def register(on: AsyncBroker) -> AsyncTaskiqDecoratedTask[[], Coroutine[Any, Any, dict[str, Any]]]:
    """report_health on a broker under its queue name, with its schedule, retries and time limit."""
    return on.register_task(
        report_health,
        task_name=REPORT_HEALTH,
        schedule=[{"interval": timedelta(seconds=interval_from_env())}],
        **REPORT_LABELS,
    )


report_health_task = register(broker())
