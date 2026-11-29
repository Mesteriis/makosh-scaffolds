{{#db}}
"""The command line: `python -m runtime.cli version` prints the version, `health` the health use case's answer, `notes
add <text>` and `notes list` work with the notes; without the database they say why and exit with 1."""
{{/db}}
{{^db}}
"""The command line: `python -m runtime.cli version` prints the version, `health` the health use case's answer."""
{{/db}}

import argparse
{{#db}}
import asyncio
{{/db}}
import sys
from collections.abc import Sequence

{{#db}}
from pydantic import ValidationError

from apps.notes.application.services import add_note, latest_notes
from apps.notes.contracts.note import NewNote, NotesUnavailableError
from apps.notes.infrastructure.repository import SqlNotesUnitOfWork
from apps.system.application.services import check_health
from apps.system.contracts.health import Health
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
{{#db}}


async def health(settings: Settings) -> Health:
    try:
        return await check_health(SettingsVersion(settings), SqlDatabaseProbe())
    finally:
        await dispose()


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


def main(argv: Sequence[str] | None = None) -> int:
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
    arguments = parser.parse_args(argv)
    settings = Settings.from_env()
    if arguments.command == "version":
        print(settings.version)
{{#db}}
    elif arguments.command == "health":
        print(asyncio.run(health(settings)).model_dump_json())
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
    else:
        print(read_health(SettingsVersion(settings)).model_dump_json())
{{/db}}
    return 0


if __name__ == "__main__":
    sys.exit(main())
