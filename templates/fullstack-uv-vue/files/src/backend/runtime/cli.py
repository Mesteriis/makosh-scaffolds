{{#db}}
"""The command line: `python -m runtime.cli version` prints the version, `health` the health use case's answer, `notes
add <text>` and `notes list` work with the notes; without the database they say why and exit with 1."""
{{/db}}
{{^db}}
"""The command line: `python -m runtime.cli version` prints the version, `health` the health use case's answer."""
{{/db}}
{{#jobs}}
# `jobs report [--wait]` queues the health report (and waits for it, at most 30 s); `jobs result <task id>` prints it.
# Without Redis they say why within 3 s and exit with 1 (docs/adr/0007).
{{/jobs}}

import argparse
{{#probed}}
import asyncio
{{/probed}}
import sys
from collections.abc import Sequence

{{#db}}
from pydantic import ValidationError

from apps.notes.application.services import add_note, latest_notes
from apps.notes.contracts.note import NewNote, NotesUnavailableError
from apps.notes.infrastructure.repository import SqlNotesUnitOfWork
{{^jobs}}
from apps.system.application.services import check_health
from apps.system.contracts.health import Health
from apps.system.infrastructure.database import SqlDatabaseProbe
{{/jobs}}
{{/db}}
{{^db}}
{{^jobs}}
from apps.system.application.services import read_health
{{/jobs}}
{{/db}}
{{#jobs}}
from apps.system.application.services import check_health, queue_report, report_result
from apps.system.contracts.health import Health
from apps.system.contracts.report import HealthReport, JobFailedError, JobsUnavailableError, no_result
from apps.system.infrastructure.jobs import BrokerJobQueue
from apps.system.infrastructure.probes import dependencies
{{/jobs}}
from apps.system.infrastructure.version import SettingsVersion
{{#db}}
from core.db.session import dispose
{{/db}}
{{#jobs}}
from core.jobs.broker import close
from core.jobs.settings import JobsNotConfiguredError, JobsSettings
{{/jobs}}
{{#telemetry}}
from core.observability.setup import setup_observability, shutdown_observability
{{/telemetry}}
from core.settings import Settings
{{#jobs}}

WAIT = 30.0
{{/jobs}}
{{#jobs}}


async def health(settings: Settings) -> Health:
    try:
        return await check_health(SettingsVersion(settings), *dependencies())
    finally:
{{#db}}
        await dispose()
{{/db}}
        await close()


async def report(task_id: str | None, wait: float) -> tuple[str, HealthReport | None]:
    """Queues the report when no task is given, then reads the task's report, polling every half second for at most
    `wait` seconds (0: once)."""
    try:
        queue = BrokerJobQueue()
        if task_id is None:
            task_id = (await queue_report(queue)).task_id
            if not wait:
                return task_id, None
            print(f"queued {task_id}", flush=True)
        loop = asyncio.get_running_loop()
        deadline = loop.time() + wait
        # Polls the result backend: the report appears in Redis, not as an event of this process.
        while (found := await report_result(queue, task_id)) is None and loop.time() < deadline:  # noqa: ASYNC110
            await asyncio.sleep(0.5)
        return task_id, found
    finally:
        await close()


def jobs(action: str, task_id: str | None, wait: bool, settings: JobsSettings) -> int:
    try:
        task_id, found = asyncio.run(report(task_id if action == "result" else None, WAIT if wait else 0))
    except JobsUnavailableError as error:
        print(f"jobs unavailable: {error}", file=sys.stderr)
        return 1
    except JobFailedError as error:
        print(error, file=sys.stderr)
        return 1
    if action == "report" and not wait:
        print(task_id)
        return 0
    if found is None:
        why = f"no result for task {task_id} in {WAIT:g} s; ask later: jobs result {task_id}"
        print(why if wait else no_result(task_id, settings.result_ttl), file=sys.stderr)
        return 1
    print(found.model_dump_json())
    return 0
{{/jobs}}
{{#db}}
{{^jobs}}


async def health(settings: Settings) -> Health:
    try:
        return await check_health(SettingsVersion(settings), SqlDatabaseProbe())
    finally:
        await dispose()
{{/jobs}}


async def notes(action: str, text: str | None) -> str:
    try:
        if action == "add":
            note = await add_note(SqlNotesUnitOfWork, NewNote(text=text or ""))
            return f"{note.id} {note.text}"
        listed = await latest_notes(SqlNotesUnitOfWork)
        return "\n".join(f"{note.id} {note.text}" for note in listed) or "no notes yet"
    finally:
        await dispose()
{{/db}}


{{^telemetry}}
def main(argv: Sequence[str] | None = None) -> int:
{{/telemetry}}
{{#telemetry}}
def run(argv: Sequence[str] | None = None) -> int:
{{/telemetry}}
    parser = argparse.ArgumentParser(prog="python -m runtime.cli")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("version", help="print the version")
    commands.add_parser("health", help="print the health answer as JSON")
{{#db}}
    notes_command = commands.add_parser("notes", help="add a note or list the latest ones")
    actions = notes_command.add_subparsers(dest="action", required=True)
    actions.add_parser("add", help="add a note").add_argument("text")
    actions.add_parser("list", help="list the latest notes")
{{/db}}
{{#jobs}}
    jobs_command = commands.add_parser("jobs", help="queue the health report or read its result")
    jobs_actions = jobs_command.add_subparsers(dest="action", required=True)
    report_command = jobs_actions.add_parser("report", help="queue the health report and print its task's id")
    report_command.add_argument("--wait", action="store_true", help=f"wait for the report, at most {WAIT:g} s")
    jobs_actions.add_parser("result", help="print a task's report").add_argument("task_id")
{{/jobs}}
    arguments = parser.parse_args(argv)
    settings = Settings.from_env()
{{#jobs}}
    try:
        jobs_settings = JobsSettings.from_env()
    except JobsNotConfiguredError as error:
        print(error, file=sys.stderr)
        return 1
{{/jobs}}
    if arguments.command == "version":
        print(settings.version)
{{#jobs}}
    elif arguments.command == "jobs":
        return jobs(
            arguments.action, getattr(arguments, "task_id", None), getattr(arguments, "wait", False), jobs_settings
        )
{{/jobs}}
{{#probed}}
    elif arguments.command == "health":
        print(asyncio.run(health(settings)).model_dump_json())
{{/probed}}
{{#db}}
    else:
        try:
            print(asyncio.run(notes(arguments.action, getattr(arguments, "text", None))))
        except NotesUnavailableError as error:
            print(f"notes unavailable: {error}", file=sys.stderr)
            return 1
        except ValidationError:
            print("a note is 1 to 500 characters", file=sys.stderr)
            return 2
{{/db}}
{{^db}}
{{^jobs}}
    else:
        print(read_health(SettingsVersion(settings)).model_dump_json())
{{/jobs}}
{{/db}}
    return 0
{{#telemetry}}


def main(argv: Sequence[str] | None = None) -> int:
    """The command, with its log lines on stderr (docs/adr/0008) and the telemetry sent before it returns."""
    try:
        setup_observability("cli")
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    try:
        return run(argv)
    finally:
        shutdown_observability()
{{/telemetry}}


if __name__ == "__main__":
    sys.exit(main())
