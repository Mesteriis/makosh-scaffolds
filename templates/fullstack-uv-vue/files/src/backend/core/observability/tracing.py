"""OpenTelemetry traces, only when OTEL_EXPORTER_OTLP_ENDPOINT is set: then a tracer provider with the service's name
and version sends spans over OTLP/HTTP in batches, and the instrumentation below is switched on once per process.
Without it no provider is set, nothing is instrumented, and an incoming traceparent is not read: the logs carry no
trace id."""

{{#db}}
from typing import Any, Protocol

{{/db}}
{{#http}}
from fastapi import FastAPI
{{/http}}
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
{{#http}}
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
{{/http}}
{{#jobs}}
from opentelemetry.instrumentation.redis import RedisInstrumentor
{{/jobs}}
{{#db}}
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
{{/db}}
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, SimpleSpanProcessor, SpanExporter

from core.observability.settings import ObservabilitySettings

{{#db}}

class AsyncEngineLike(Protocol):
    """SQLAlchemy's AsyncEngine, by what is used of it: SQLAlchemy is imported by core.db only (docs/adr/0006)."""

    @property
    def sync_engine(self) -> Any: ...


{{/db}}
# One export waits at most 2 s, so that a receiver that does not answer cannot hold a process that stops.
EXPORT_TIMEOUT = 2
_provider: TracerProvider | None = None


def configure_tracing(settings: ObservabilitySettings, exporter: SpanExporter | None = None) -> bool:
    """Sets the tracer provider when there is somewhere to send spans (or the tests' exporter); True when tracing."""
    global _provider
    if _provider is not None:
        return True
    if exporter is None and not settings.otlp_endpoint:
        return False
    provider = TracerProvider(
        resource=Resource.create({"service.name": settings.service, "service.version": settings.version})
    )
    if exporter is None:
        endpoint = settings.otlp_endpoint.rstrip("/") + "/v1/traces"
        provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint, timeout=EXPORT_TIMEOUT)))
    else:
        provider.add_span_processor(SimpleSpanProcessor(exporter))
    trace.set_tracer_provider(provider)
    _provider = provider
{{#jobs}}
    RedisInstrumentor().instrument()
{{/jobs}}
    return True


def tracing() -> bool:
    return _provider is not None
{{#http}}


def instrument_app(app: FastAPI) -> None:
    if tracing():
        FastAPIInstrumentor.instrument_app(app, excluded_urls="/metrics")
{{/http}}
{{#db}}


def instrument_engine(engine: AsyncEngineLike) -> None:
    if tracing():
        # opentelemetry-instrumentation-sqlalchemy 0.66b2 declares SQLAlchemy below 2.1 and, without skip_dep_check,
        # instruments nothing on 2.1; the engine events it hooks are those of 2.0, and make check-integration checks
        # that the statements are spans.
        SQLAlchemyInstrumentor().instrument(engine=engine.sync_engine, skip_dep_check=True)
{{/db}}


def flush_tracing(within: float) -> None:
    """Sends what is left, waiting at most `within` seconds; a receiver that is not there loses the spans, not time.
    The provider stays: a process that exits normally shuts it down then, with nothing left to send."""
    if _provider is not None:
        _provider.force_flush(timeout_millis=int(within * 1000))
