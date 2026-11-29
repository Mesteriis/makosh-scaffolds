"""The notes on PostgreSQL: the repository on a session, and the unit of work that gives it one."""

from types import TracebackType
from typing import Self

from sqlalchemy import func, select
from sqlalchemy.exc import DBAPIError, InterfaceError, OperationalError
from sqlalchemy.ext.asyncio import AsyncSession

from apps.notes.contracts.note import NotesUnavailableError, NoteView
from apps.notes.infrastructure.tables import NoteRow
from core.db.settings import DatabaseNotConfiguredError
from core.db.uow import UnitOfWork


def unreachable(error: BaseException) -> bool:
    """A database that is not there: no connection, a lost one, a timeout. An error of the code or the schema (no
    table, a constraint) is not one: it goes on as it is."""
    if isinstance(error, (OperationalError, InterfaceError, OSError)):
        return True
    return isinstance(error, DBAPIError) and (error.connection_invalidated or isinstance(error.orig, OSError))


class SqlNoteRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, text: str) -> NoteView:
        row = NoteRow(text=text)
        self._session.add(row)
        await self._session.flush()
        return NoteView(id=row.id, text=row.text)

    async def latest(self, limit: int) -> list[NoteView]:
        rows = await self._session.scalars(select(NoteRow).order_by(NoteRow.id.desc()).limit(limit))
        return [NoteView(id=row.id, text=row.text) for row in rows]

    async def count(self) -> int:
        return int(await self._session.scalar(select(func.count()).select_from(NoteRow)) or 0)


class SqlNotesUnitOfWork:
    """A unit of work with the notes' repository; storage errors become NotesUnavailableError with the reason."""

    def __init__(self) -> None:
        self._unit = UnitOfWork()
        self._notes: SqlNoteRepository | None = None

    @property
    def notes(self) -> SqlNoteRepository:
        if self._notes is None:
            raise RuntimeError("the unit of work is used outside its async with block")
        return self._notes

    async def __aenter__(self) -> Self:
        try:
            await self._unit.__aenter__()
        except DatabaseNotConfiguredError as error:
            raise NotesUnavailableError(str(error)) from None
        self._notes = SqlNoteRepository(self._unit.session)
        return self

    async def commit(self) -> None:
        await self._unit.commit()

    async def __aexit__(
        self, kind: type[BaseException] | None, error: BaseException | None, trace: TracebackType | None
    ) -> None:
        self._notes = None
        try:
            await self._unit.__aexit__(kind, error, trace)
        except Exception as closing:
            if error is None and unreachable(closing):
                raise NotesUnavailableError("the database does not answer: " + type(closing).__name__) from closing
            if error is None:
                raise
        if error is not None and unreachable(error):
            raise NotesUnavailableError("the database does not answer: " + type(error).__name__) from error
