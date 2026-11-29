"""The one place an entry point sets observability up, and shuts it down before it exits."""

from opentelemetry.sdk.trace.export import SpanExporter

{{#sentry}}
from core.observability.errors import configure_errors, flush_errors
{{/sentry}}
from core.observability.logs import configure_logging
from core.observability.settings import ObservabilitySettings
from core.observability.tracing import configure_tracing, flush_tracing

# Spans get 2 s and Sentry 1 s: a stopping process waits at most 3 s on telemetry, whatever the receivers do.
TRACES_FLUSH = 2.0
{{#sentry}}
ERRORS_FLUSH = 1.0
{{/sentry}}


def setup_observability(entry: str, exporter: SpanExporter | None = None) -> ObservabilitySettings:
    """Logs, traces and error reports, as configured, for an entry point: api, worker, scheduler, bot or cli."""
    settings = ObservabilitySettings.from_env(entry)
    configure_logging(settings)
    configure_tracing(settings, exporter)
{{#sentry}}
    configure_errors(settings)
{{/sentry}}
    return settings


def shutdown_observability() -> None:
    """Sends what is left within its budget; call it last, before the process exits."""
    flush_tracing(TRACES_FLUSH)
{{#sentry}}
    flush_errors(ERRORS_FLUSH)
{{/sentry}}
