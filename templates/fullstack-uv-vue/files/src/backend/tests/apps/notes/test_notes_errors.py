"""notes_unavailable (docs/adr/0009): a fixed text for the client, the reason in the log."""

import logging
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from core.app import create_app


@pytest.fixture
def api_log(caplog: pytest.LogCaptureFixture) -> Iterator[pytest.LogCaptureFixture]:
    """The API's log lines. caplog listens on the "api" logger itself: a setup of the logging may replace the root's
    handlers, caplog's among them."""
    logger = logging.getLogger("api")
    logger.addHandler(caplog.handler)
    yield caplog
    logger.removeHandler(caplog.handler)


@pytest.mark.parametrize(("method", "path"), [("get", "/api/v1/notes"), ("post", "/api/v1/notes")])
def test_without_the_database_the_notes_answer_notes_unavailable(
    method: str, path: str, api_log: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("DB_PASSWORD", raising=False)
    answer = TestClient(create_app()).request(method.upper(), path, json={"text": "a note"})
    body = answer.json()
    body.pop("request_id", None)
    assert (answer.status_code, body) == (
        503,
        {"code": "notes_unavailable", "message": "The notes cannot be reached now.", "retryable": True},
    )
    assert "notes_unavailable: DB_PASSWORD is not set" in api_log.text
