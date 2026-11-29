"""The unit of work: one session and its transaction. Nothing is committed unless commit() is called; leaving the
block without it, or with an error, rolls back."""

from types import TracebackType
from typing import Self

from sqlalchemy.ext.asyncio import AsyncSession

from core.db.session import sessions


class UnitOfWork:
    def __init__(self) -> None:
        self._session: AsyncSession | None = None

    @property
    def session(self) -> AsyncSession:
        if self._session is None:
            raise RuntimeError("the unit of work is used outside its async with block")
        return self._session

    async def __aenter__(self) -> Self:
        self._session = sessions()()
        return self

    async def commit(self) -> None:
        await self.session.commit()

    async def __aexit__(
        self, kind: type[BaseException] | None, error: BaseException | None, trace: TracebackType | None
    ) -> None:
        session, self._session = self.session, None
        try:
            await session.rollback()
        finally:
            await session.close()
