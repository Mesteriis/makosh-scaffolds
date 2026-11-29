"""Structured logs through structlog on top of the standard library: the template's own logging.getLogger(...) loggers,
uvicorn's, aiogram's, taskiq's and SQLAlchemy's lines go through one formatter, as JSON (LOG_FORMAT=console for a
person). Each line has the time, the level, the logger, the service, the request and job ids of its context, the trace
and span ids when a trace is being recorded, and nothing secret (redact.py). New code may log with keys through
get_logger(name)."""

import logging
import sys
from collections.abc import MutableMapping
from typing import Any

import structlog
from opentelemetry import trace

from core.observability.context import request_id, task_id
from core.observability.redact import known_secrets, scrub
from core.observability.settings import ObservabilitySettings

EventDict = MutableMapping[str, Any]


def _ids(_: Any, __: str, event: EventDict) -> EventDict:
    if (request := request_id()) is not None:
        event.setdefault("request_id", request)
    if (task := task_id()) is not None:
        event.setdefault("task_id", task)
    # Only a span being recorded gives ids: without a tracer provider (no OTEL_EXPORTER_OTLP_ENDPOINT) there are none,
    # not even from an incoming traceparent or Sentry's own trace context.
    current = trace.get_current_span()
    if current.is_recording():
        span = current.get_span_context()
        event["trace_id"] = format(span.trace_id, "032x")
        event["span_id"] = format(span.span_id, "016x")
    return event


class _Stderr(logging.StreamHandler):  # type: ignore[type-arg]
    """Writes to whatever sys.stderr is when a line is written, not when the handler was made (tests replace it)."""

    @property
    def stream(self) -> Any:
        return sys.stderr

    @stream.setter
    def stream(self, _: Any) -> None:
        pass


def configure_logging(settings: ObservabilitySettings) -> None:
    secrets = known_secrets()

    def service(_: Any, __: str, event: EventDict) -> EventDict:
        event["service"] = settings.service
        return event

    def redacted(_: Any, __: str, event: EventDict) -> EventDict:
        return scrub(event, secrets)  # type: ignore[no-any-return]

    shared: list[Any] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        service,
        _ids,
    ]
    renderer = (
        structlog.processors.JSONRenderer()
        if settings.format == "json"
        else structlog.dev.ConsoleRenderer(colors=False)
    )
    handler = _Stderr()
    handler.setFormatter(
        structlog.stdlib.ProcessorFormatter(
            foreign_pre_chain=shared,
            processors=[
                structlog.stdlib.ProcessorFormatter.remove_processors_meta,
                structlog.processors.format_exc_info,
                redacted,
                renderer,
            ],
        )
    )
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(settings.level)
    structlog.configure(
        processors=[*shared, structlog.stdlib.ProcessorFormatter.wrap_for_formatter],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=False,
    )


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """A logger that takes keys: get_logger(__name__).info("report", notes=3)."""
    return structlog.stdlib.get_logger(name)
