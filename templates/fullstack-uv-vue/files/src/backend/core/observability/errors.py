"""Error reports to Sentry, only when SENTRY_DSN is set (a secret: from the environment only, never in a file of the
project). No traces through Sentry — OpenTelemetry has them — and nothing personal: sentry-sdk 3 collects users,
request bodies, headers, query data and stack frame variables by default; all of that is off here (the code around a
frame stays, as the report's context), and every event is scrubbed
like a log line before it goes."""

from typing import Any

import sentry_sdk
from sentry_sdk.types import DataCollectionUserOptions

from core.observability.redact import known_secrets, scrub
from core.observability.settings import ObservabilitySettings

QUIET: DataCollectionUserOptions = {
    "user_info": False,
    "cookies": {"mode": "off"},
    # No request header at all: the SDK's list of sensitive names misses some (X-Forwarded-For carries the client).
    "http_headers": {"request": {"mode": "off"}},
    "http_bodies": [],
    "database_query_data": False,
    "stack_frame_variables": False,
    "queues": False,
}


def configure_errors(settings: ObservabilitySettings, transport: Any = None) -> bool:
    """Starts Sentry when there is a DSN; True when it reports. `transport` is the tests' stand-in for the network."""
    if not settings.sentry_dsn:
        return False
    secrets = known_secrets()

    def before_send(event: Any, _: Any) -> Any:
        return scrub(event, secrets)

    sentry_sdk.init(
        dsn=settings.sentry_dsn,
        environment=settings.sentry_environment,
        release=settings.version,
        traces_sample_rate=0,
        # No sentry-trace or baggage header on the process's outgoing requests: the baggage carries the DSN's key, and
        # by default goes to every address (the trace collector's too). OpenTelemetry propagates the traces.
        trace_propagation_targets=[],
        data_collection=QUIET,
        before_send=before_send,
        **({"transport": transport} if transport is not None else {}),
    )
    return True


def flush_errors(within: float) -> None:
    if sentry_sdk.is_initialized():
        sentry_sdk.flush(timeout=within)
