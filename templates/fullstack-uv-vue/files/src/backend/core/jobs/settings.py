"""The jobs' own settings (docs/adr/0007), read when the broker is first needed or an entry point starts: where Redis
is, how long a result lives, how long a stopping worker waits for its tasks, and which broker runs them."""

import os
import sys
from dataclasses import dataclass, field
from typing import Literal, Self


class JobsNotConfiguredError(ValueError):
    """A jobs setting is wrong; the message says which."""


def whole(name: str, default: int, low: int, high: int) -> int:
    rule = f"{name} must be a whole number from {low} to {high}"
    try:
        value = int(os.environ.get(name) or default)
    except ValueError:
        raise JobsNotConfiguredError(rule) from None
    if not low <= value <= high:
        raise JobsNotConfiguredError(rule)
    return value


@dataclass(frozen=True)
class JobsSettings:
    host: str = "127.0.0.1"
    port: int = 6379
    password: str = field(default="", repr=False)
    result_ttl: int = 3600
    shutdown_grace: int = 8
    broker: Literal["redis", "memory"] = "redis"

    @property
    def address(self) -> str:
        return f"{self.host}:{self.port}"

    @classmethod
    def from_env(cls) -> Self:
        broker = os.environ.get("JOBS_BROKER") or "redis"
        if broker not in ("redis", "memory"):
            raise JobsNotConfiguredError(f'JOBS_BROKER must be unset or "redis" (got "{broker}")')
        settings = cls(
            host=os.environ.get("REDIS_HOST") or "127.0.0.1",
            port=whole("REDIS_PORT", 6379, 1, 65535),
            password=os.environ.get("REDIS_PASSWORD", ""),
            result_ttl=whole("JOBS_RESULT_TTL", 3600, 1, 30 * 86400),
            shutdown_grace=whole("JOBS_SHUTDOWN_GRACE", 8, 0, 3600),
            broker="memory" if broker == "memory" else "redis",
        )
        # The memory broker runs a task in the process that queues it: in the API, the bot or the command line, with no
        # worker and no result after a restart. That is what the tests want, and nothing else, so it is refused outside
        # them rather than logged.
        if settings.broker == "memory" and "pytest" not in sys.modules:
            raise JobsNotConfiguredError(
                f"JOBS_BROKER=memory is for the tests only: unset it to queue jobs in Redis at {settings.address}"
            )
        return settings
