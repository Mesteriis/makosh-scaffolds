"""Against PostgreSQL in a container (testcontainers, needs Docker): migrations up, down and up, the notes through the
unit of work, the health with the database there and not. make check-integration runs it; make check leaves it out."""

import asyncio
import socket
from collections.abc import Coroutine, Iterator
from pathlib import Path
from typing import Any

import pytest
from alembic import command
from alembic.config import Config
from testcontainers.community.postgres import PostgresContainer

from apps.notes.application.services import add_note, count_notes, latest_notes
from apps.notes.contracts.note import NewNote, NotesUnavailableError
from apps.notes.infrastructure.repository import SqlNotesUnitOfWork
from apps.system.application.services import check_health
from apps.system.infrastructure.database import SqlDatabaseProbe
from core.db.session import dispose

pytestmark = pytest.mark.integration
IMAGE = "postgres:19.0-alpine"
ALEMBIC = Config(str(Path(__file__).resolve().parents[2] / "alembic.ini"))


def run[T](work: Coroutine[Any, Any, T]) -> T:
    """Each test's coroutines run in their own loop; the engine is closed before the loop is."""

    async def scenario() -> T:
        try:
            return await work
        finally:
            await dispose()

    return asyncio.run(scenario())


@pytest.fixture(scope="module")
def database() -> Iterator[PostgresContainer]:
    with PostgresContainer(IMAGE, driver=None) as container:
        yield container


@pytest.fixture(autouse=True)
def settings(database: PostgresContainer, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DB_HOST", database.get_container_host_ip())
    monkeypatch.setenv("DB_PORT", str(database.get_exposed_port(5432)))
    monkeypatch.setenv("DB_USER", database.username)
    monkeypatch.setenv("DB_PASSWORD", database.password)
    monkeypatch.setenv("DB_NAME", database.dbname)
    command.upgrade(ALEMBIC, "head")


class Version:
    def version(self) -> str:
        return "9.9.9"


def closed_port() -> str:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return str(probe.getsockname()[1])


def test_the_migrations_go_down_and_up_again() -> None:
    command.downgrade(ALEMBIC, "base")
    command.upgrade(ALEMBIC, "head")


def test_the_tables_and_the_latest_migration_agree() -> None:
    command.check(ALEMBIC)


def test_notes_are_written_and_read_through_the_unit_of_work() -> None:
    before = run(count_notes(SqlNotesUnitOfWork))
    run(add_note(SqlNotesUnitOfWork, NewNote(text="first")))
    run(add_note(SqlNotesUnitOfWork, NewNote(text="second")))
    assert [note.text for note in run(latest_notes(SqlNotesUnitOfWork, limit=2))] == ["second", "first"]
    assert run(count_notes(SqlNotesUnitOfWork)) == before + 2


def test_what_is_not_committed_is_not_kept() -> None:
    async def without_commit() -> None:
        async with SqlNotesUnitOfWork() as work:
            await work.notes.add("dropped")

    before = run(count_notes(SqlNotesUnitOfWork))
    run(without_commit())
    assert run(count_notes(SqlNotesUnitOfWork)) == before


def test_the_health_is_ok_with_the_database_and_degraded_without(monkeypatch: pytest.MonkeyPatch) -> None:
    assert run(check_health(Version(), SqlDatabaseProbe())).status == "ok"
    monkeypatch.setenv("DB_PORT", closed_port())
    assert run(check_health(Version(), SqlDatabaseProbe())).status == "degraded"


def test_without_the_database_the_notes_say_why(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DB_PORT", closed_port())
    with pytest.raises(NotesUnavailableError, match=r"^the database does not answer"):
        run(latest_notes(SqlNotesUnitOfWork))
