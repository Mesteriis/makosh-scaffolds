"""Prometheus metrics (docs/adr/0008). The API serves them at /metrics, outside /api: nginx passes /api/ only, so they
are not seen through the frontend's port; the worker serves its own on WORKER_METRICS_PORT, when it is set. Single
processes: run uvicorn with more than one worker and prometheus-client needs PROMETHEUS_MULTIPROC_DIR."""

{{#http}}
from fastapi import FastAPI, Response
{{/http}}
{{#http}}
{{^jobs}}
from prometheus_client import REGISTRY, CollectorRegistry, Gauge, generate_latest
{{/jobs}}
{{#jobs}}
from prometheus_client import REGISTRY, CollectorRegistry, Counter, Gauge, Histogram, generate_latest, start_http_server
{{/jobs}}
from prometheus_client.exposition import CONTENT_TYPE_LATEST
from prometheus_fastapi_instrumentator import Instrumentator
{{/http}}
{{^http}}
{{^jobs}}
from prometheus_client import Gauge
{{/jobs}}
{{#jobs}}
from prometheus_client import Counter, Gauge, Histogram, start_http_server
{{/jobs}}
{{/http}}

DEPENDENCY_UP = Gauge(
    "app_dependency_up", "1 while a dependency answers the health check, 0 while it does not", ["dependency"]
)
{{#jobs}}
JOBS_RECEIVED = Counter("app_jobs_received_total", "Jobs a worker took", ["task"])
JOBS_DONE = Counter("app_jobs_done_total", "Jobs that ended, by outcome", ["task", "outcome"])
JOB_SECONDS = Histogram("app_job_seconds", "How long a job ran", ["task"])
{{/jobs}}


def dependency_up(dependency: str, up: bool) -> None:
    DEPENDENCY_UP.labels(dependency=dependency).set(1 if up else 0)
{{#http}}


def expose_metrics(app: FastAPI) -> None:
    """Requests by route template (not the raw path: unknown paths are one series, handler="none"), method and status
    class, and their durations; /metrics itself is left out, and out of the OpenAPI document. The request metrics live
    in the app's own registry (the library registers them once per process, so a second app would count nowhere);
    /metrics gives the process's metrics and the app's."""
    own = CollectorRegistry()
    Instrumentator(excluded_handlers=["/metrics"], registry=own).instrument(app)

    @app.get("/metrics", include_in_schema=False)
    def metrics() -> Response:
        return Response(generate_latest(REGISTRY) + generate_latest(own), media_type=CONTENT_TYPE_LATEST)
{{/http}}
{{#jobs}}


def job_received(task: str) -> None:
    JOBS_RECEIVED.labels(task=task).inc()


def job_done(task: str, failed: bool, seconds: float) -> None:
    JOBS_DONE.labels(task=task, outcome="failed" if failed else "succeeded").inc()
    JOB_SECONDS.labels(task=task).observe(seconds)


def serve_metrics(port: int, host: str) -> None:
    """The worker's metrics on their own port, in a thread of the process."""
    start_http_server(port, addr=host)
{{/jobs}}
