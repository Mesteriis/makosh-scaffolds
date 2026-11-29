# 0008. Observability: structured logs, request ids, traces and metrics

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

Plain log lines from several processes cannot be followed across a request: nothing says which line belongs to which
{{#jobs}}
request or job, nor how long each step took. A job queued by the API runs in another process, and its lines lose the
request that queued it.
{{/jobs}}
{{^jobs}}
request, nor how long each step took.
{{/jobs}}
Secrets end up in logs and error reports unless something removes them on the way.

## Decision

{{^sentry}}
- **One setup per entry point.** `core/observability/` holds the logging, the request and task ids, the tracing and
  the metrics;
{{/sentry}}
{{#sentry}}
- **One setup per entry point.** `core/observability/` holds the logging, the request and task ids, the tracing, the
  metrics and the error reports;
{{/sentry}}
  each entry point calls `setup_observability(<entry>)` once when it starts and `shutdown_observability()` when it
  stops. Only `core.observability` imports structlog, OpenTelemetry, prometheus-client and the like (0003); the rest of
  the code logs with the standard `logging`.
- **Logs.** structlog over the standard `logging`, so that the libraries' lines (uvicorn, SQLAlchemy, taskiq, aiogram)
  go through the same formatter. One JSON object per line on stderr (`LOG_FORMAT=console` for reading at a terminal):
  time in UTC, level, logger, event, `service`, `request_id`, `task_id`, and `trace_id` and `span_id` while a span is
  recorded, that is only when traces are sent. `LOG_LEVEL` (INFO) sets the level; a wrong value stops the entry point
  with the reason.
- **Secrets never reach a line.** Values under secret-like keys (password, token, secret, dsn, authorization, cookie,
  api key, credential), the user and password or key between an address's `://` and `@`, bot tokens, and the values of
  this process's own secrets (`DB_PASSWORD`, `REDIS_PASSWORD`, `BOT_TOKEN`, `SENTRY_DSN`) are replaced with `***`.
  Spans are not scrubbed: an error's text recorded on a span goes to the collector as it is, so the collector is
  trusted like the logs' store, and an error's message names no secret.
- **Request ids.**
{{#http}}
  - The API takes `X-Request-ID` from the request when it is at most 64 of `A-Z a-z 0-9 . _ -`, makes one otherwise,
    and sends it back in the answer's `X-Request-ID`.
{{/http}}
{{#bot}}
  - The bot gives each update the id `update-<update id>`.
{{/bot}}
{{#jobs}}
  - A job carries the id of the request that queued it in its `request_id` label, and has its own `task_id`; a job the
    scheduler queued has the request id `schedule`.
{{/jobs}}
{{^jobs}}
  - The ids are in every line logged while the request is handled.
{{/jobs}}
{{#jobs}}
  - The ids are in every line logged while the request or the job is handled.
{{/jobs}}
- **Traces.** OpenTelemetry, sent over OTLP/HTTP to `OTEL_EXPORTER_OTLP_ENDPOINT` (`/v1/traces` added) and only then:
  without it no tracer provider is set, nothing is sent and no line carries a `trace_id`. `OTEL_SDK_DISABLED=true`
  turns it off; `OTEL_SERVICE_NAME` names the process (default: the project's name and the entry point, and compose
  sets it for each service). No collector comes with the project.
{{#http}}
  - Each request to the API is a span (`/metrics` left out); a `traceparent` header from the caller makes it a child of
    the caller's span.
{{/http}}
{{#db}}
  - Each SQL statement is a span.
{{/db}}
{{#jobs}}
  - Queueing a job puts the trace context in the job's labels: the worker's span is a child of the span that queued
    it, so the API, Redis and the worker share one trace. Redis commands are spans.
{{/jobs}}
{{#frontend}}
  - The frontend sends `traceparent` with its requests to its own origin (the API), so a request's trace starts in
    the browser; its spans are sent only when `VITE_OTEL_ENDPOINT` is set at build time.
{{/frontend}}
- **Metrics.** Prometheus, through prometheus-client.
{{#http}}
  - The API serves them at `/metrics`, outside `/api` and outside the OpenAPI document: requests by route template
    (an unknown path counts as `handler="none"`, so stray paths add no series), method and status class, and their
    durations; the process's own metrics.
{{#frontend}}
  - nginx passes `/api/` only: `/metrics` is not seen through the frontend's port. A collector in the stack reads
    `backend:8000/metrics`.
{{/frontend}}
{{^frontend}}
  - Its port is published on 127.0.0.1 only: `/metrics` is seen from this machine and from the stack's network.
{{/frontend}}
{{/http}}
{{#probed}}
  - `app_dependency_up{dependency=...}` is 1 while a dependency answers the health check, 0 while it does not.
{{/probed}}
{{#jobs}}
  - The worker counts jobs received, done by outcome (`succeeded`, `failed`) and their durations by task, and serves
    them on `WORKER_METRICS_PORT` when it is set (127.0.0.1; in compose the stack's network, no port published).
    taskiq's own `PrometheusMiddleware` is not used: it sets `PROMETHEUS_MULTIPROC_DIR` in the process's environment
    and listens on 0.0.0.0:9000 by default.
{{/jobs}}
  - Each service is one process (scale with more containers): prometheus-client's multiprocess mode is not needed.
    Running uvicorn with `--workers` would need `PROMETHEUS_MULTIPROC_DIR`.
{{#sentry}}
- **Error reports.** Sentry, with `SENTRY_DSN` (none without it) and `SENTRY_ENVIRONMENT`. It gets errors only: no
  Sentry tracing (`traces_sample_rate=0`, OpenTelemetry traces) and no `sentry-trace` or `baggage` header on the
  process's outgoing requests (the baggage would carry the DSN's key to every address); `data_collection` keeps out
  the user, cookies, request headers and bodies, database query data, queue arguments and local variables; what is
  left is scrubbed as a log line is.
{{#frontend}}
  - The frontend reports to Sentry only when `VITE_SENTRY_DSN` is set at build time; without it Sentry's code is not
    loaded. The same data stays out, and an error of an API answer carries its `request_id`. A browser's DSN is public:
    it is in the bundle. Put it in CI or the build's environment, never in a committed file.
{{/frontend}}
{{/sentry}}
{{^sentry}}
- **Stopping.** `shutdown_observability()` sends what is left: spans within 2 s. An unreachable collector delays a
  stop by that much and no more.
{{/sentry}}
{{#sentry}}
- **Stopping.** `shutdown_observability()` sends what is left: spans within 2 s, error reports within 1 s. An
  unreachable collector or Sentry delays a stop by that much and no more.
{{/sentry}}
{{#jobs}}
{{#db}}
  The worker's budget is 8 s for the running jobs, 5 s for the broker, 2 s for the database and 3 s for the telemetry:
  compose gives it 20 s.
{{/db}}
{{^db}}
  The worker's budget is 8 s for the running jobs, 5 s for the broker and 3 s for the telemetry: compose gives it
  20 s.
{{/db}}
{{/jobs}}

## Consequences

- A request's lines, its jobs' lines and its trace are found by one `request_id`; with a collector, by one
  `trace_id`.
- Logs are JSON by default: read them with `jq`, or set `LOG_FORMAT=console`.
- New code logs with `logging.getLogger(__name__)`; it needs no import of structlog.
- The telemetry settings reach the containers from the root `.env` only (`env_file`); the shell's environment alone
  does not.

## Alternatives considered

- loguru: its own logger beside the standard one, so the libraries' lines would need a bridge.
- OpenTelemetry logs: the collector would become a requirement for reading logs at all.
- `trace_id` in every line without a collector: an id that leads nowhere.
{{#jobs}}
- taskiq's `PrometheusMiddleware`: see above.
{{/jobs}}
