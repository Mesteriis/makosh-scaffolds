"""Entry point: reads the settings and serves the API."""

{{#jobsOrTelemetry}}
import sys

{{/jobsOrTelemetry}}
import uvicorn

{{#jobs}}
from core.jobs.settings import JobsNotConfiguredError, JobsSettings
{{/jobs}}
{{#telemetry}}
from core.observability.settings import ObservabilitySettings
{{/telemetry}}
from core.settings import Settings


def main() -> None:
    settings = Settings.from_env()
{{#jobs}}
    try:
        # Wrong jobs settings stop the API before it serves, not at the first report.
        JobsSettings.from_env()
    except JobsNotConfiguredError as error:
        sys.exit(str(error))
{{/jobs}}
{{#telemetry}}
    try:
        # Wrong observability settings stop the API before it serves.
        ObservabilitySettings.from_env("api")
    except ValueError as error:
        sys.exit(str(error))
{{/telemetry}}
{{^telemetry}}
    uvicorn.run("core.app:create_app", factory=True, host=settings.host, port=settings.port)
{{/telemetry}}
{{#telemetry}}
    # No log config of uvicorn's own: its lines go through the app's structured logs (core/observability/logs.py).
    uvicorn.run("core.app:create_app", factory=True, host=settings.host, port=settings.port, log_config=None)
{{/telemetry}}


if __name__ == "__main__":
    main()
