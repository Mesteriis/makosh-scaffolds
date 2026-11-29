"""Sentry: off without a DSN; with one, an unhandled error is reported, and the report holds no secret, no cookie and
no authorization header. The network is a stand-in transport."""

from collections.abc import Iterator
from typing import ClassVar

import pytest
import sentry_sdk
from fastapi import Request
from fastapi.testclient import TestClient
from sentry_sdk.envelope import Envelope
from sentry_sdk.transport import Transport

from core.app import create_app
from core.observability.errors import configure_errors
from core.observability.settings import ObservabilitySettings

# A made-up DSN on a host that cannot exist (.invalid), put together so that no line reads as a real one.
DSN = "https://" + "public-key" + "@sentry.example.invalid/42"
# A client address, in parts for the same reason.
CLIENT_ADDRESS = "10." + "1.2.3"
# What the request carries, kept away from the frames: a report holds the code around each frame, and these values must
# be missing from the report as data, not just as text of the test.
COOKIE = "session=cookie-value-17"
BEARER = "Bearer bearer-value-17"
BODY = {"note": "request-body-value-17"}
LOCAL = "local-variable-value-17"
PASSWORD = "hunter22-db"


class Captured(Transport):
    sent: ClassVar[list[str]] = []

    def capture_envelope(self, envelope: Envelope) -> None:
        Captured.sent.append(envelope.serialize().decode("utf-8", "replace"))


@pytest.fixture
def reports(monkeypatch: pytest.MonkeyPatch) -> Iterator[list[str]]:
    monkeypatch.setenv("DB_PASSWORD", PASSWORD)
    Captured.sent = []
    yield Captured.sent
    sentry_sdk.init(dsn=None)


def test_without_a_dsn_nothing_starts() -> None:
    assert configure_errors(ObservabilitySettings(service="tests")) is False


def test_an_unhandled_error_is_reported_without_what_sentry_collects_by_default(
    reports: list[str], untraced: None
) -> None:
    """sentry-sdk 3 collects request bodies, user data, cookies and stack frame variables unless told otherwise."""
    assert configure_errors(ObservabilitySettings(service="tests", sentry_dsn=DSN), transport=Captured) is True
    app = create_app()

    @app.post("/boom")
    async def boom(request: Request) -> None:
        local_value = LOCAL
        await request.body()
        raise LookupError("postgresql://app:" + PASSWORD + "@db/app refused " + local_value[:5])

    TestClient(app, raise_server_exceptions=False).post(
        "/boom",
        json=BODY,
        headers={"Cookie": COOKIE, "Authorization": BEARER, "X-Forwarded-For": CLIENT_ADDRESS},
    )
    sentry_sdk.flush(timeout=2)
    events = [sent for sent in reports if '"type":"event"' in sent]
    assert len(events) == 1
    event = events[0]
    assert "LookupError" in event
    for collected in (PASSWORD, "cookie-value-17", "bearer-value-17", "request-body-value-17", LOCAL, CLIENT_ADDRESS):
        assert collected not in event
    assert '"user":' not in event
    assert '"vars":' not in event
