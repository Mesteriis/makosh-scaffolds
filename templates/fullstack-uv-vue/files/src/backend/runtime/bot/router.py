{{#db}}
"""The bot's handlers: /start greets, /health answers with the system context's health, /note <text> adds a note and
/notes shows the latest five. A router joins one dispatcher only, so each dispatcher gets a new one from
create_router()."""
{{/db}}
{{^db}}
"""The bot's handlers: /start greets, /health answers with the system context's health. A router joins one dispatcher
only, so each dispatcher gets a new one from create_router()."""
{{/db}}
{{#jobs}}
# /report queues the health report for the worker and answers with its task's id, or that it could not (why: in the log).
{{/jobs}}

{{#probed}}
import logging

{{/probed}}
from aiogram import Router
{{#db}}
from aiogram.filters import Command, CommandObject, CommandStart
{{/db}}
{{^db}}
from aiogram.filters import Command, CommandStart
{{/db}}
from aiogram.types import Message
{{#db}}
from pydantic import ValidationError
{{/db}}

{{#db}}
from apps.notes.application.services import add_note, latest_notes
from apps.notes.contracts.note import NewNote, NotesUnavailableError
from apps.notes.infrastructure.repository import SqlNotesUnitOfWork
{{^jobs}}
from apps.system.application.services import check_health
from apps.system.infrastructure.database import SqlDatabaseProbe
{{/jobs}}
{{/db}}
{{^db}}
{{^jobs}}
from apps.system.application.services import read_health
{{/jobs}}
{{/db}}
{{#jobs}}
from apps.system.application.services import check_health, queue_report
from apps.system.contracts.report import JobsUnavailableError
from apps.system.infrastructure.jobs import BrokerJobQueue
from apps.system.infrastructure.probes import dependencies
{{/jobs}}
from apps.system.infrastructure.version import SettingsVersion
from core.settings import Settings

{{#db}}
{{^jobs}}
GREETING = "Hello! Send /health to see how the service is, /note <text> to add a note and /notes to see them."
{{/jobs}}
{{#jobs}}
GREETING = (
    "Hello! Send /health to see how the service is, /note <text> to add a note, /notes to see them and /report to have"
    " the worker report the health."
)
{{/jobs}}
{{/db}}
{{^db}}
{{^jobs}}
GREETING = "Hello! Send /health to see how the service is."
{{/jobs}}
{{#jobs}}
GREETING = "Hello! Send /health to see how the service is and /report to have the worker report it."
{{/jobs}}
{{/db}}
{{#probed}}
log = logging.getLogger("bot")
{{/probed}}


def create_router() -> Router:
    router = Router(name="bot")

    @router.message(CommandStart())
    async def start(message: Message) -> None:
        await message.answer(GREETING)

    @router.message(Command("health"))
    async def health(message: Message) -> None:
{{^jobs}}
{{#db}}
        answer = await check_health(SettingsVersion(Settings.from_env()), SqlDatabaseProbe())
{{/db}}
{{^db}}
        answer = read_health(SettingsVersion(Settings.from_env()))
{{/db}}
{{/jobs}}
{{#jobs}}
        answer = await check_health(SettingsVersion(Settings.from_env()), *dependencies())
{{/jobs}}
        await message.answer(f"{answer.status}, version {answer.version}")
{{#jobs}}

    @router.message(Command("report"))
    async def report(message: Message) -> None:
        try:
            queued = await queue_report(BrokerJobQueue())
        except JobsUnavailableError as error:
            # The chat gets a fixed text; why (an address, an exception) goes to the log only.
            log.warning("jobs unavailable: %s", error)
            await message.answer("Jobs are unavailable now; try again later.")
        else:
            await message.answer(f"Queued, task {queued.task_id}.")
{{/jobs}}
{{#db}}

    @router.message(Command("note"))
    async def note(message: Message, command: CommandObject) -> None:
        try:
            added = await add_note(SqlNotesUnitOfWork, NewNote(text=command.args or ""))
        except ValidationError:
            await message.answer("Send the note's text after /note, up to 500 characters.")
        except NotesUnavailableError as error:
            log.warning("notes unavailable: %s", error)
            await message.answer("Notes are unavailable now; try again later.")
        else:
            await message.answer(f"Noted, #{added.id}.")

    @router.message(Command("notes"))
    async def notes(message: Message) -> None:
        try:
            listed = await latest_notes(SqlNotesUnitOfWork)
        except NotesUnavailableError as error:
            log.warning("notes unavailable: %s", error)
            await message.answer("Notes are unavailable now; try again later.")
        else:
            await message.answer("\n".join(f"#{item.id} {item.text}" for item in listed) or "No notes yet.")
{{/db}}

    return router
