"""The notes' use cases. Each runs in one unit of work; only add_note commits. The entry points pass the unit of work
(NotesUnitOfWorkFactory) they were given."""

from apps.notes.contracts.note import NewNote, NoteView
from apps.notes.domain.ports import NotesUnitOfWorkFactory

__all__ = ["NotesUnitOfWorkFactory", "add_note", "count_notes", "latest_notes"]


async def add_note(unit: NotesUnitOfWorkFactory, note: NewNote) -> NoteView:
    async with unit() as work:
        added = await work.notes.add(note.text)
        await work.commit()
    return added


async def latest_notes(unit: NotesUnitOfWorkFactory, limit: int = 5) -> list[NoteView]:
    async with unit() as work:
        return await work.notes.latest(limit)


async def count_notes(unit: NotesUnitOfWorkFactory) -> int:
    async with unit() as work:
        return await work.notes.count()
