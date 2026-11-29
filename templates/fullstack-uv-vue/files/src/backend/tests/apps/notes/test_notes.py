"""The notes' use cases on a repository in memory: no database, as in make check."""

import asyncio
from types import TracebackType
from typing import Self

import pytest
from pydantic import ValidationError

from apps.notes.application.services import add_note, count_notes, latest_notes
from apps.notes.contracts.note import NewNote, NoteView


class MemoryNotes:
    def __init__(self) -> None:
        self.rows: list[NoteView] = []

    async def add(self, text: str) -> NoteView:
        self.rows.append(NoteView(id=len(self.rows) + 1, text=text))
        return self.rows[-1]

    async def latest(self, limit: int) -> list[NoteView]:
        return list(reversed(self.rows))[:limit]

    async def count(self) -> int:
        return len(self.rows)


class MemoryUnit:
    """A unit of work that keeps what was added only when committed, as the real one does."""

    store = MemoryNotes()
    commits = 0

    def __init__(self) -> None:
        self._pending = MemoryNotes()

    @property
    def notes(self) -> MemoryNotes:
        return self._pending

    async def __aenter__(self) -> Self:
        self._pending.rows = list(MemoryUnit.store.rows)
        return self

    async def commit(self) -> None:
        MemoryUnit.store.rows = list(self._pending.rows)
        MemoryUnit.commits += 1

    async def __aexit__(
        self, kind: type[BaseException] | None, error: BaseException | None, trace: TracebackType | None
    ) -> None:
        self._pending = MemoryNotes()


@pytest.fixture(autouse=True)
def empty_store() -> None:
    MemoryUnit.store = MemoryNotes()
    MemoryUnit.commits = 0


def test_a_note_added_is_listed_first_and_counted() -> None:
    async def scenario() -> tuple[NoteView, list[NoteView], int]:
        await add_note(MemoryUnit, NewNote(text="first"))
        second = await add_note(MemoryUnit, NewNote(text="second"))
        return second, await latest_notes(MemoryUnit), await count_notes(MemoryUnit)

    second, listed, count = asyncio.run(scenario())
    assert second == NoteView(id=2, text="second")
    assert [note.text for note in listed] == ["second", "first"]
    assert count == 2
    assert MemoryUnit.commits == 2


def test_reading_commits_nothing() -> None:
    asyncio.run(latest_notes(MemoryUnit))
    assert MemoryUnit.commits == 0


@pytest.mark.parametrize("text", ["", "x" * 501])
def test_a_note_is_1_to_500_characters(text: str) -> None:
    with pytest.raises(ValidationError):
        NewNote(text=text)
