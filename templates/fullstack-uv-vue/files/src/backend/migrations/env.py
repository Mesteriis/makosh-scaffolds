"""Alembic's environment: the address from DatabaseSettings, the tables from the contexts' infrastructure, migrations run
on the async engine."""

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import create_async_engine

import apps.notes.infrastructure.tables  # noqa: F401  (registers the notes' table on Base.metadata)
from core.db.base import Base
from core.db.settings import DatabaseSettings

if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name, disable_existing_loggers=False)


def migrate(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=Base.metadata, compare_type=True)
    with context.begin_transaction():
        context.run_migrations()


async def run() -> None:
    engine = create_async_engine(DatabaseSettings.from_env().url())
    try:
        async with engine.connect() as connection:
            await connection.run_sync(migrate)
    finally:
        await engine.dispose()


if context.is_offline_mode():
    raise SystemExit("offline migrations are not used here: run them against the database (make migrate)")
asyncio.run(run())
