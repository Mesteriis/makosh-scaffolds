"""What the notes context needs from storage: a repository inside a unit of work that owns the transaction."""

from collections.abc import Callable
from types import TracebackType
from typing import Protocol, Self

from apps.notes.contracts.note import NoteView


class NoteRepository(Protocol):
    async def add(self, text: str) -> NoteView: ...

    async def latest(self, limit: int) -> list[NoteView]: ...

    async def count(self) -> int: ...


class NotesUnitOfWork(Protocol):
    @property
    def notes(self) -> NoteRepository: ...

    async def __aenter__(self) -> Self: ...

    async def __aexit__(
        self, kind: type[BaseException] | None, error: BaseException | None, trace: TracebackType | None
    ) -> None: ...

    async def commit(self) -> None: ...


NotesUnitOfWorkFactory = Callable[[], NotesUnitOfWork]
