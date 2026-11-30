{{^contract}}
"""POST and GET /api/v1/notes on a repository in memory, and 503 when the notes are unavailable."""
{{/contract}}
{{#contract}}
"""POST and GET /api/v1/notes on a repository in memory; notes_unavailable is tests/apps/notes/test_notes_errors.py's."""
{{/contract}}

{{^contract}}
import logging
from collections.abc import Iterator
{{/contract}}
from types import TracebackType
from typing import ClassVar, Self

import pytest
from fastapi.testclient import TestClient

from apps.notes.api.router import unit_of_work
from apps.notes.application.services import NotesUnitOfWorkFactory
{{^contract}}
from apps.notes.contracts.note import NotesUnavailableError, NoteView
{{/contract}}
{{#contract}}
from apps.notes.contracts.note import NoteView
{{/contract}}
from core.app import create_app
{{^contract}}


@pytest.fixture
def api_log(caplog: pytest.LogCaptureFixture) -> Iterator[pytest.LogCaptureFixture]:
    """The API's log lines. caplog listens on the "api" logger itself: a setup of the logging may replace the root's
    handlers, caplog's among them."""
    logger = logging.getLogger("api")
    logger.addHandler(caplog.handler)
    yield caplog
    logger.removeHandler(caplog.handler)
{{/contract}}


class Notes:
    rows: ClassVar[list[NoteView]] = []

    async def add(self, text: str) -> NoteView:
        Notes.rows.append(NoteView(id=len(Notes.rows) + 1, text=text))
        return Notes.rows[-1]

    async def latest(self, limit: int) -> list[NoteView]:
        return list(reversed(Notes.rows))[:limit]

    async def count(self) -> int:
        return len(Notes.rows)


class MemoryUnit:
    """The routes' storage in memory: what the API does with it, not how it is stored (that is test_postgres)."""

    @property
    def notes(self) -> Notes:
        return Notes()

    async def __aenter__(self) -> Self:
        return self

    async def commit(self) -> None: ...

    async def __aexit__(
        self, kind: type[BaseException] | None, error: BaseException | None, trace: TracebackType | None
    ) -> None: ...
{{^contract}}


class Unavailable:
    @property
    def notes(self) -> Notes:
        raise AssertionError("not reached")

    async def __aenter__(self) -> Self:
        raise NotesUnavailableError("DB_PASSWORD is not set: the database's password")

    async def commit(self) -> None: ...

    async def __aexit__(
        self, kind: type[BaseException] | None, error: BaseException | None, trace: TracebackType | None
    ) -> None: ...
{{/contract}}


@pytest.fixture(autouse=True)
def empty_store() -> None:
    Notes.rows = []


def client(unit: NotesUnitOfWorkFactory) -> TestClient:
    app = create_app()
    app.dependency_overrides[unit_of_work] = lambda: unit
    return TestClient(app)


def test_a_note_is_added_and_listed() -> None:
    api = client(MemoryUnit)
    added = api.post("/api/v1/notes", json={"text": "first"})
    assert (added.status_code, added.json()) == (201, {"id": 1, "text": "first"})
    assert api.get("/api/v1/notes").json() == [{"id": 1, "text": "first"}]


def test_an_empty_note_is_refused() -> None:
    assert client(MemoryUnit).post("/api/v1/notes", json={"text": ""}).status_code == 422
{{^contract}}


def test_without_the_database_the_notes_answer_503_with_a_fixed_text(api_log: pytest.LogCaptureFixture) -> None:
    """The client reads a fixed text; why (a setting, an address, an exception) goes to the log only."""
    answer = client(Unavailable).get("/api/v1/notes")
    assert (answer.status_code, answer.json()) == (503, {"detail": "The notes cannot be reached now."})
    assert "DB_PASSWORD is not set: the database's password" in api_log.text
{{/contract}}
