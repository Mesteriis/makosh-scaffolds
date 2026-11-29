"""Entry point: reads the settings and serves the API."""

{{#jobs}}
import sys

{{/jobs}}
import uvicorn

{{#jobs}}
from core.jobs.settings import JobsNotConfiguredError, JobsSettings
{{/jobs}}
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
    uvicorn.run("core.app:create_app", factory=True, host=settings.host, port=settings.port)


if __name__ == "__main__":
    main()
