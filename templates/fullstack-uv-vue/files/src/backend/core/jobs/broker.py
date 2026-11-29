"""The jobs' broker, one per process, made when first needed (docs/adr/0007): taskiq on Redis Streams with a consumer
group, results kept in Redis for JOBS_RESULT_TTL seconds, a failing task run at most 3 times. Under pytest,
JOBS_BROKER=memory runs the tasks in the process instead."""

from taskiq import AsyncBroker, InMemoryBroker, SimpleRetryMiddleware
from taskiq_redis import RedisAsyncResultBackend, RedisStreamBroker

from core.jobs.connection import options, url
from core.jobs.settings import JobsSettings

# A task left unacknowledged (its worker was killed, or stopped before it ended) goes to another worker once it has been
# idle this long: on the next message that worker reads, as taskiq-redis claims such tasks only after a read. Above the
# longest task's timeout, or a running task would be taken over.
REDELIVER_AFTER_MS = 600_000
# The stream keeps about this many messages; older ones are trimmed (an unacknowledged one among them is lost).
STREAM_LENGTH = 10_000
# Attempts in all, the first one included (taskiq's SimpleRetryMiddleware counts them so).
ATTEMPTS = 3

_broker: AsyncBroker | None = None


def make(settings: JobsSettings, redeliver_after_ms: int = REDELIVER_AFTER_MS) -> AsyncBroker:
    retries = SimpleRetryMiddleware(default_retry_count=ATTEMPTS)
    if settings.broker == "memory":
        return InMemoryBroker(await_inplace=True).with_middlewares(retries)
    return (
        RedisStreamBroker(
            url(settings),
            # The consumer group, made by the first worker, reads the stream from its start: a job queued before any
            # worker ever ran is not skipped (taskiq-redis' default, "$", would start after it).
            consumer_id="0",
            maxlen=STREAM_LENGTH,
            approximate=True,
            idle_timeout=redeliver_after_ms,
            **options(settings),
        )
        .with_result_backend(
            RedisAsyncResultBackend(url(settings), result_ex_time=settings.result_ttl, **options(settings))
        )
        .with_middlewares(retries)
    )


def broker() -> AsyncBroker:
    global _broker
    if _broker is None:
        _broker = make(JobsSettings.from_env())
    return _broker


async def close() -> None:
    """Closes the broker's connections, if it was made. The broker stays, with its tasks registered: its next use opens
    new connections, in whatever event loop runs then."""
    if _broker is not None:
        await _broker.shutdown()
