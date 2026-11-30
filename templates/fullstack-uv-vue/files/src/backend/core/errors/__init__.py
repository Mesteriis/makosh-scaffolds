"""The API's errors (docs/adr/0009). Each error is a definition: its code, its HTTP status, the text the client reads
and whether trying again may help. The shared ones are here; a context declares its own in contracts/errors.py. The
text is fixed: what went wrong in detail (a setting, an address, an exception) goes to the log, never to the client.
Only what a definition's text names in braces is filled in, from what the code raising the error passes for it."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import ClassVar


@dataclass(frozen=True)
class ErrorDefinition:
    code: str
    status: int
    message: str
    retryable: bool

    def text(self, params: Mapping[str, object]) -> str:
        return self.message.format_map(params)


_DEFINED: dict[str, ErrorDefinition] = {}


def define(code: str, status: int, message: str, *, retryable: bool) -> ErrorDefinition:
    """A new error; a code defined twice stops the import, so two errors never answer under one code."""
    if code in _DEFINED:
        raise ValueError(f"the error code {code} is defined twice")
    _DEFINED[code] = definition = ErrorDefinition(code, status, message, retryable)
    return definition


def codes() -> list[str]:
    """Every code defined so far, sorted: the OpenAPI document's ErrorCode."""
    return sorted(_DEFINED)


VALIDATION_FAILED = define("validation_failed", 422, "The request is not valid: see the details.", retryable=False)
INTERNAL_ERROR = define("internal_error", 500, "Something went wrong on our side.", retryable=False)


class AppError(Exception):
    """An error the API answers with its definition. The exception's own text is the detail, for the log; `params`
    fill the definition's text, and so must be safe to show."""

    definition: ClassVar[ErrorDefinition]

    def __init__(self, detail: str = "", **params: object) -> None:
        super().__init__(detail)
        self.params = params
