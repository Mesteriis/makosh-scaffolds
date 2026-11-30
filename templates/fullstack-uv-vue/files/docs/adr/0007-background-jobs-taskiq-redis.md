# 0007. Background jobs: taskiq on Redis Streams

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

Some work does not belong to a request: it runs on a schedule, takes long, or must survive the caller. Without a
decision of its own, it runs in the request handler or in a loop of its own in each process, retries are written by
hand, and nobody can say whether a job runs once, at least once or not at all when a process dies.

## Decision

- Jobs are taskiq tasks on Redis: `RedisStreamBroker` from taskiq-redis, a Redis Stream with one consumer group,
  results in Redis. `core/jobs/` holds the settings, the connection to Redis and the broker, one per process; only
  `core.jobs`, the contexts' `infrastructure/` and `runtime/` import taskiq, taskiq-redis and redis
  (`tests/architecture/test_import_boundaries.py` checks it).
- A job that joins contexts lives in `runtime/jobs.py`, which the contexts may not import; they queue it by its name
  (`apps/system/contracts/report.py`), through a port. Only the queueing is synchronous: the caller gets the task's id
  (`POST /api/v1/system/report` answers 202), and the result is read later.
- The broker is delivery, not storage: the domain's state lives in PostgreSQL, or in no store yet; a job's result is
  kept in Redis for `JOBS_RESULT_TTL` seconds (3600) and is gone after that.
- **Delivery is at least once.** taskiq acknowledges a message (`XACK`) after the job has run and its result is
  saved. A job whose worker was killed, or stopped before the job ended, stays unacknowledged in the group's pending
  list; once it has been idle 10 minutes, another worker claims it (`XAUTOCLAIM`) and runs it again, on the next
  message that worker reads: taskiq-redis claims such messages only after a read that got a new one. The scheduler
  queues one every `WORKER_INTERVAL` seconds.
- In a project without the scheduler, a left job waits for the next job to be queued.
- A job may run twice, so jobs are idempotent: `report_health` only reads.
- The redelivery wait (10 minutes) is far above any job's time limit (`report_health`: 30 s), or a running job would
  be taken over. A failing job runs at most 3 times in all (`SimpleRetryMiddleware`); then its error is its result,
  and the log says so. There is no dead-letter queue: add one as its own decision when a job's failure needs handling.
- The stream keeps about 10 000 messages; older ones are trimmed, an unacknowledged one among them is lost.
- **Without Redis, nothing waits for long.**
  - Every connection gives up after 2 s and reads after 5 s, and redis-py does not retry them.
  - Queueing and reading a result give up after 3 s: the API answers 503 and the bot that it could not, with a fixed
    text and the reason in their log; the command line says why.
  - The health says `degraded` while Redis does not answer.
  - The worker and the scheduler wait for Redis 30 s when they start, then stop with the reason, code 1; a worker that
    loses Redis stops the same way. compose starts them again (`restart: unless-stopped`).
  - The scheduler logs a tick Redis does not take as one warning and tries again on the next.
{{^telemetry}}
- **Stopping.** SIGTERM makes the worker take no more jobs and wait for the running ones `JOBS_SHUTDOWN_GRACE`
  seconds (8), then close the broker within 5 s; compose gives it 15 s.
{{/telemetry}}
{{#telemetry}}
- **Stopping.** SIGTERM makes the worker take no more jobs and wait for the running ones `JOBS_SHUTDOWN_GRACE`
  seconds (8), then close the broker within 5 s and send its telemetry within 3 s (0008); compose gives it 20 s.
{{/telemetry}}
  - A job still running then is not cancelled: taskiq would record the cancellation as the job's error and
    acknowledge it. The worker leaves it unacknowledged instead, for another worker to run again.
  - The scheduler stops at once.
- **One scheduler.** Two of them send every scheduled job twice: the schedule lives in the tasks' labels, with no lock
  between schedulers. compose runs one, and says not to scale it; workers scale. A scheduler that may run twice needs
  a schedule source with a lock in Redis, in its own record.
- `JOBS_BROKER=memory` runs the jobs in the process that queues them, without Redis: the tests of `make check` use
  it, and it is refused outside pytest, so that no environment runs its jobs inside the API by mistake.
- `make check-integration` runs the jobs through Redis in a container (testcontainers; it needs Docker): the result
  comes back, the message is acknowledged, a failing job runs 3 times, a killed worker's job runs again on another,
  the stream is trimmed, a result expires.

## Consequences

- A slow or scheduled piece of work is a task in `runtime/jobs.py` or in a context's `infrastructure/`, with a port
  for the entry points that queue it.
- Redis is one more service to run and watch. Its password, when set, is an argument of the server's process: `ps`
  shows it inside the Redis container, and only there.

## Alternatives considered

- A loop in each process (the worker before this record): no queue, no retries, and two workers do the same work.
- Redis lists (`ListQueueBroker`): a message is gone once read, so a killed worker loses its job.
- Celery: more to configure, synchronous at its core.
{{^telemetry}}
- A dead-letter queue and OpenTelemetry now: no job needs them yet.
{{/telemetry}}
{{#telemetry}}
- A dead-letter queue now: no job needs one yet.
{{/telemetry}}
