{{#db}}
"""The bot's handlers: /start greets, /health answers with the system context's health, /note <text> adds a note and
/notes shows the latest five. A router joins one dispatcher only, so each dispatcher gets a new one from
create_router()."""
{{/db}}
{{^db}}
"""The bot's handlers: /start greets, /health answers with the system context's health. A router joins one dispatcher
only, so each dispatcher gets a new one from create_router()."""
{{/db}}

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
from apps.system.application.services import check_health
from apps.system.infrastructure.database import SqlDatabaseProbe
{{/db}}
{{^db}}
from apps.system.application.services import read_health
{{/db}}
from apps.system.infrastructure.version import SettingsVersion
from core.settings import Settings

{{#db}}
GREETING = "Hello! Send /health to see how the service is, /note <text> to add a note and /notes to see them."
{{/db}}
{{^db}}
GREETING = "Hello! Send /health to see how the service is."
{{/db}}


def create_router() -> Router:
    router = Router(name="bot")

    @router.message(CommandStart())
    async def start(message: Message) -> None:
        await message.answer(GREETING)

    @router.message(Command("health"))
    async def health(message: Message) -> None:
{{#db}}
        answer = await check_health(SettingsVersion(Settings.from_env()), SqlDatabaseProbe())
{{/db}}
{{^db}}
        answer = read_health(SettingsVersion(Settings.from_env()))
{{/db}}
        await message.answer(f"{answer.status}, version {answer.version}")
{{#db}}

    @router.message(Command("note"))
    async def note(message: Message, command: CommandObject) -> None:
        try:
            added = await add_note(SqlNotesUnitOfWork, NewNote(text=command.args or ""))
        except ValidationError:
            await message.answer("Send the note's text after /note, up to 500 characters.")
        except NotesUnavailableError as error:
            await message.answer(f"Notes are unavailable: {error}")
        else:
            await message.answer(f"Noted, #{added.id}.")

    @router.message(Command("notes"))
    async def notes(message: Message) -> None:
        try:
            listed = await latest_notes(SqlNotesUnitOfWork)
        except NotesUnavailableError as error:
            await message.answer(f"Notes are unavailable: {error}")
        else:
            await message.answer("\n".join(f"#{item.id} {item.text}" for item in listed) or "No notes yet.")
{{/db}}

    return router
