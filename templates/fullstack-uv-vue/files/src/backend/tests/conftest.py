{{#jobs}}
"""make check runs the jobs on taskiq's in-memory broker, in the test's own process, without Redis (docs/adr/0007); the
broker allows it under pytest only. make check-integration's tests make their own broker on Redis in a container."""
{{/jobs}}
{{^jobs}}
"""The tests' shared fixtures."""
{{/jobs}}

{{#jobs}}
import os
{{/jobs}}
{{#telemetry}}
from collections.abc import Iterator

import pytest
from opentelemetry import trace
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import NoOpTracerProvider

from core.observability import tracing
from core.observability.settings import ObservabilitySettings
{{/telemetry}}
{{#jobs}}

os.environ["JOBS_BROKER"] = "memory"
{{/jobs}}
{{#telemetry}}

# One tracer provider for the tests that need spans: OpenTelemetry takes a provider once per process. A test that needs
# no tracing sets the module's provider aside with `untraced`.
SPANS = InMemorySpanExporter()


@pytest.fixture(autouse=True)
def nowhere(monkeypatch: pytest.MonkeyPatch) -> None:
    """No test sends to a real collector or Sentry, whatever the shell or CI has set."""
    for name in ("OTEL_EXPORTER_OTLP_ENDPOINT", "SENTRY_DSN"):
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def spans() -> Iterator[InMemorySpanExporter]:
    tracing.configure_tracing(ObservabilitySettings(service="tests"), SPANS)
    SPANS.clear()
    yield SPANS
    SPANS.clear()


@pytest.fixture
def untraced(monkeypatch: pytest.MonkeyPatch) -> None:
    """As in a process without OTEL_EXPORTER_OTLP_ENDPOINT: no provider of ours, none in OpenTelemetry's API."""
    monkeypatch.setattr(tracing, "_provider", None)
    monkeypatch.setattr(trace, "_TRACER_PROVIDER", NoOpTracerProvider())
{{/telemetry}}
