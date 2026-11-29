"""The request and job identifiers of the current context: an HTTP request, a bot update, a job."""

import re
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar

REQUEST_ID_HEADER = "X-Request-ID"
_VALID = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
_request_id: ContextVar[str | None] = ContextVar("request_id", default=None)
_task_id: ContextVar[str | None] = ContextVar("task_id", default=None)


def new_request_id() -> str:
    return uuid.uuid4().hex


def accepted_request_id(given: str | None) -> str:
    """The caller's request id when it is up to 64 of [A-Za-z0-9._-], a new one otherwise."""
    return given if given is not None and _VALID.fullmatch(given) else new_request_id()


def request_id() -> str | None:
    return _request_id.get()


def task_id() -> str | None:
    return _task_id.get()


@contextmanager
def bound(*, request: str | None = None, task: str | None = None) -> Iterator[None]:
    """The given identifiers for the block; the ones before it come back after."""
    tokens = [
        _request_id.set(request) if request is not None else None,
        _task_id.set(task) if task is not None else None,
    ]
    try:
        yield
    finally:
        if tokens[1] is not None:
            _task_id.reset(tokens[1])
        if tokens[0] is not None:
            _request_id.reset(tokens[0])


def adopt(*, request: str | None, task: str | None) -> None:
    """Sets the identifiers for the rest of the current asyncio task: a job runs in a task of its own."""
    _request_id.set(request)
    _task_id.set(task)
