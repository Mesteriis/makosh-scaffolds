"""The observability settings, read once when an entry point starts (setup_observability)."""

import os
{{^sentry}}
from dataclasses import dataclass
{{/sentry}}
{{#sentry}}
from dataclasses import dataclass, field
{{/sentry}}
from typing import Literal, Self


class ObservabilityNotConfiguredError(ValueError):
    """An observability setting is wrong; the message says which."""


@dataclass(frozen=True)
class ObservabilitySettings:
    service: str
    version: str = "0.1.0"
    level: str = "INFO"
    format: Literal["json", "console"] = "json"
    # The OTLP/HTTP base address (OTEL_EXPORTER_OTLP_ENDPOINT); empty: no traces are made or sent.
    otlp_endpoint: str = ""
{{#sentry}}
    sentry_dsn: str = field(default="", repr=False)
    sentry_environment: str = "development"
{{/sentry}}
{{#jobs}}
    # The worker's metrics server (WORKER_METRICS_PORT, WORKER_METRICS_HOST): none without a port.
    metrics_port: int | None = None
    metrics_host: str = "127.0.0.1"
{{/jobs}}

    @classmethod
    def from_env(cls, entry: str) -> Self:
        level = (os.environ.get("LOG_LEVEL") or "INFO").upper()
        if level not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            raise ObservabilityNotConfiguredError("LOG_LEVEL must be DEBUG, INFO, WARNING, ERROR or CRITICAL")
        shape = os.environ.get("LOG_FORMAT") or "json"
        if shape not in ("json", "console"):
            raise ObservabilityNotConfiguredError('LOG_FORMAT must be "json" or "console"')
        disabled = (os.environ.get("OTEL_SDK_DISABLED") or "").lower() == "true"
{{#jobs}}
        port: int | None = None
        if raw := os.environ.get("WORKER_METRICS_PORT", "").strip():
            rule = "WORKER_METRICS_PORT must be a TCP port"
            try:
                port = int(raw)
            except ValueError:
                raise ObservabilityNotConfiguredError(rule) from None
            if not 0 < port < 65536:
                raise ObservabilityNotConfiguredError(rule)
{{/jobs}}
        return cls(
            service=os.environ.get("OTEL_SERVICE_NAME") or "{{name}}-" + entry,
            version=os.environ.get("APP_VERSION") or "0.1.0",
            level=level,
            format="console" if shape == "console" else "json",
            otlp_endpoint="" if disabled else os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT", "").strip(),
{{#sentry}}
            sentry_dsn=os.environ.get("SENTRY_DSN", "").strip(),
            sentry_environment=os.environ.get("SENTRY_ENVIRONMENT") or "development",
{{/sentry}}
{{#jobs}}
            metrics_port=port,
            metrics_host=os.environ.get("WORKER_METRICS_HOST") or "127.0.0.1",
{{/jobs}}
        )
