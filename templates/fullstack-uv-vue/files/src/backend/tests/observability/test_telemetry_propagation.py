"""Sentry adds no header of its own to the process's outgoing requests: by default it sends sentry-trace and a baggage
that holds the DSN's key to every address, the trace collector's included."""

import threading
import urllib.request
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
import sentry_sdk
from sentry_sdk.envelope import Envelope
from sentry_sdk.transport import Transport

from core.observability.errors import configure_errors
from core.observability.settings import ObservabilitySettings

# Made up, on a host that cannot exist, and put together so that no line reads as a real DSN.
DSN = "https://" + "propagationkey" + "@sentry.example.invalid/42"


class Nowhere(Transport):
    def capture_envelope(self, envelope: Envelope) -> None:
        pass


@pytest.fixture
def headers() -> Iterator[tuple[str, list[dict[str, str]]]]:
    """A local server that keeps each request's headers; its address and the headers it got."""
    got: list[dict[str, str]] = []

    class Keep(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            got.append({name.lower(): value for name, value in self.headers.items()})
            self.send_response(204)
            self.end_headers()

        def log_message(self, *args: object) -> None:
            pass

    server = HTTPServer(("127.0.0.1", 0), Keep)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}/", got
    server.shutdown()
    sentry_sdk.init(dsn=None)


def test_sentry_adds_no_header_to_outgoing_requests(headers: tuple[str, list[dict[str, str]]], untraced: None) -> None:
    address, got = headers
    assert configure_errors(ObservabilitySettings(service="tests", sentry_dsn=DSN), transport=Nowhere) is True
    urllib.request.urlopen(address, timeout=5).close()
    assert len(got) == 1
    assert "sentry-trace" not in got[0]
    assert "baggage" not in got[0]
    assert not any("propagationkey" in value for value in got[0].values())
