"""The engine and the sessions: made on first use from DatabaseSettings, one per process, closed by dispose()."""

import asyncio

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from core.db.settings import DatabaseSettings
{{#telemetry}}
from core.observability.tracing import instrument_engine
{{/telemetry}}

_engine: AsyncEngine | None = None
_sessions: async_sessionmaker[AsyncSession] | None = None


def engine() -> AsyncEngine:
    global _engine
    if _engine is None:
        # asyncpg's connect gives up after 5 s: a host that does not answer makes a use case fail fast, not hang.
        _engine = create_async_engine(
            DatabaseSettings.from_env().url(), pool_pre_ping=True, connect_args={"timeout": 5}
        )
{{#telemetry}}
        # The queries' spans, while tracing (docs/adr/0008).
        instrument_engine(_engine)
{{/telemetry}}
    return _engine


def sessions() -> async_sessionmaker[AsyncSession]:
    global _sessions
    if _sessions is None:
        _sessions = async_sessionmaker(engine(), autoflush=False, expire_on_commit=False)
    return _sessions


async def ping(within: float = 2.0) -> None:
    """SELECT 1 within `within` seconds; raises when the database does not answer."""
    async with asyncio.timeout(within), engine().connect() as connection:
        await connection.execute(text("SELECT 1"))


async def dispose() -> None:
    """Closes the engine's connections; the next use makes a new engine."""
    global _engine, _sessions
    current, _engine, _sessions = _engine, None, None
    if current is not None:
        await current.dispose()
