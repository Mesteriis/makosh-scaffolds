"""X-Request-ID on every response, the caller's when it is a sane one; the request's log lines carry it; a traceparent
gives the trace id only while tracing."""

import json
import logging
from typing import Any

import pytest
from fastapi.testclient import TestClient
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from core.app import create_app

TRACEPARENT = "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01"


def health_line(err: str) -> dict[str, Any]:
    found: list[dict[str, Any]] = [
        json.loads(line) for line in err.splitlines() if line.startswith("{") and '"probe health"' in line
    ]
    assert len(found) == 1, err
    return found[0]


def app_with_a_logging_route() -> TestClient:
    app = create_app()

    @app.get("/probe")
    def probe() -> dict[str, str]:
        logging.getLogger("probe").info("probe health")
        return {}

    return TestClient(app)


@pytest.mark.parametrize(("given", "kept"), [("req-1.a_B", True), ("x" * 65, False), ("bad id", False), (None, False)])
def test_the_response_has_the_request_id(given: str | None, kept: bool, untraced: None) -> None:
    headers = {"X-Request-ID": given} if given is not None else {}
    answer = TestClient(create_app()).get("/api/v1/system/health", headers=headers).headers["X-Request-ID"]
    if kept:
        assert answer == given
    else:
        assert len(answer) == 32 and int(answer, 16) >= 0


def test_the_requests_lines_carry_its_id_and_no_trace_id_without_tracing(
    capsys: pytest.CaptureFixture[str], untraced: None
) -> None:
    client = app_with_a_logging_route()
    capsys.readouterr()
    client.get("/probe", headers={"X-Request-ID": "req-7", "traceparent": TRACEPARENT})
    line = health_line(capsys.readouterr().err)
    assert line["request_id"] == "req-7"
    assert "trace_id" not in line


def test_while_tracing_the_line_has_the_callers_trace_id(
    capsys: pytest.CaptureFixture[str], spans: InMemorySpanExporter
) -> None:
    client = app_with_a_logging_route()
    capsys.readouterr()
    client.get("/probe", headers={"traceparent": TRACEPARENT})
    assert health_line(capsys.readouterr().err)["trace_id"] == "0af7651916cd43dd8448eb211c80319c"
    assert "GET /probe" in [span.name for span in spans.get_finished_spans()]
