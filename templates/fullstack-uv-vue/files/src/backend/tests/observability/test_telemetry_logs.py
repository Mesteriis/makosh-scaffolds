"""The log lines: JSON with the time, the level, the logger, the service, the ids of their context, the trace ids only
while a span is recorded, and nothing secret."""

import json
import logging
from typing import Any

import pytest
from opentelemetry import trace
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from core.observability.context import bound
from core.observability.logs import configure_logging, get_logger
from core.observability.settings import ObservabilityNotConfiguredError, ObservabilitySettings


def lines(err: str) -> list[dict[str, Any]]:
    return [json.loads(line) for line in err.splitlines() if line.startswith("{")]


@pytest.fixture(autouse=True)
def json_logs(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("DB_PASSWORD", "REDIS_PASSWORD", "BOT_TOKEN", "SENTRY_DSN"):
        monkeypatch.delenv(name, raising=False)
    configure_logging(ObservabilitySettings(service="{{name}}-tests"))


def test_a_standard_library_line_is_json_with_its_context(capsys: pytest.CaptureFixture[str]) -> None:
    with bound(request="req-1", task="task-9"):
        logging.getLogger("worker").info("health %s, version %s", "ok", "1.2.3")
    (line,) = lines(capsys.readouterr().err)
    assert {key: line[key] for key in ("event", "level", "logger", "service", "request_id", "task_id")} == {
        "event": "health ok, version 1.2.3",
        "level": "info",
        "logger": "worker",
        "service": "{{name}}-tests",
        "request_id": "req-1",
        "task_id": "task-9",
    }
    assert line["timestamp"].endswith("Z")


def test_a_line_outside_a_span_has_no_trace_id(capsys: pytest.CaptureFixture[str], untraced: None) -> None:
    logging.getLogger("x").warning("nothing traced")
    (line,) = lines(capsys.readouterr().err)
    assert "trace_id" not in line and "span_id" not in line and "request_id" not in line


def test_a_line_inside_a_span_has_its_trace_and_span_ids(
    capsys: pytest.CaptureFixture[str], spans: InMemorySpanExporter
) -> None:
    with trace.get_tracer("tests").start_as_current_span("work") as span:
        get_logger("x").info("inside", notes=3)
        context = span.get_span_context()
    (line,) = lines(capsys.readouterr().err)
    assert (line["event"], line["notes"]) == ("inside", 3)
    assert line["trace_id"] == format(context.trace_id, "032x")
    assert line["span_id"] == format(context.span_id, "016x")


def test_secrets_never_reach_a_line(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DB_PASSWORD", "hunter22-db")
    configure_logging(ObservabilitySettings(service="tests"))
    try:
        raise OSError("connect to postgresql://app:" + "hunter22-db" + "@db/app failed")
    except OSError:
        logging.getLogger("db").exception("password hunter22-db did not work")
    get_logger("x").info("settings", password="hunter22-db", token="1234567890:AAH-abcdefghijklmnopqrstuvwxyz_0123")
    err = capsys.readouterr().err
    assert "hunter22-db" not in err and "AAH-abcdefghijklmnopqrstuvwxyz_0123" not in err
    assert len(lines(err)) == 2


@pytest.mark.parametrize(
    ("name", "value", "rule"),
    [
        ("LOG_LEVEL", "LOUD", "LOG_LEVEL must be DEBUG, INFO, WARNING, ERROR or CRITICAL"),
        ("LOG_FORMAT", "xml", 'LOG_FORMAT must be "json" or "console"'),
    ],
)
def test_wrong_settings_are_refused_with_their_rule(
    monkeypatch: pytest.MonkeyPatch, name: str, value: str, rule: str
) -> None:
    monkeypatch.setenv(name, value)
    with pytest.raises(ObservabilityNotConfiguredError) as refused:
        ObservabilitySettings.from_env("api")
    assert str(refused.value) == rule


def test_the_service_is_the_project_and_the_entry_point_unless_named(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OTEL_SERVICE_NAME", raising=False)
    assert ObservabilitySettings.from_env("worker").service == "{{name}}-worker"
    monkeypatch.setenv("OTEL_SERVICE_NAME", "reports")
    assert ObservabilitySettings.from_env("worker").service == "reports"


def test_without_an_endpoint_nothing_is_traced(monkeypatch: pytest.MonkeyPatch, untraced: None) -> None:
    from core.observability.tracing import configure_tracing, tracing

    monkeypatch.delenv("OTEL_EXPORTER_OTLP_ENDPOINT", raising=False)
    assert configure_tracing(ObservabilitySettings.from_env("api")) is False
    assert tracing() is False
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://127.0.0.1:4318")
    monkeypatch.setenv("OTEL_SDK_DISABLED", "true")
    assert ObservabilitySettings.from_env("api").otlp_endpoint == ""
