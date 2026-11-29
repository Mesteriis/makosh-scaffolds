"""What never goes into a log line or an error report: values under secret-like keys, credentials in addresses,
bot tokens, and the values of the secrets this process was given (DB_PASSWORD, REDIS_PASSWORD, BOT_TOKEN, SENTRY_DSN)."""

import os
import re
from collections.abc import Mapping
from typing import Any

MASK = "***"
SECRET_KEYS = re.compile(r"pass(word|wd)?|secret|token|dsn|authorization|cookie|api[_-]?key|credential", re.IGNORECASE)
# The user and password, or the key of a Sentry DSN, between an address's :// and its @: all of it goes.
CREDENTIALS = re.compile(r"(\b[a-z][a-z0-9+.-]*://)[^/\s@]+@", re.IGNORECASE)
# A Telegram bot token: digits, a colon, 30 or more letters, digits, - and _; also inside an address's /bot<token>/,
# where no word boundary comes before the digits.
BOT_TOKEN = re.compile(r"(?<![0-9])\d{5,16}:[A-Za-z0-9_-]{30,}(?![A-Za-z0-9_-])")
SECRET_ENV = ("DB_PASSWORD", "REDIS_PASSWORD", "BOT_TOKEN", "SENTRY_DSN")


def known_secrets() -> tuple[str, ...]:
    """The secrets of this process's environment, long enough not to mask ordinary words."""
    return tuple(value for name in SECRET_ENV if len(value := os.environ.get(name, "")) >= 6)


def scrub_text(text: str, secrets: tuple[str, ...] = ()) -> str:
    for secret in secrets:
        text = text.replace(secret, MASK)
    return BOT_TOKEN.sub(MASK, CREDENTIALS.sub(r"\1" + MASK + "@", text))


def scrub(value: Any, secrets: tuple[str, ...] = ()) -> Any:
    """A copy of value with secret-like keys masked and every string scrubbed, in dicts, lists and tuples."""
    if isinstance(value, str):
        return scrub_text(value, secrets)
    if isinstance(value, Mapping):
        return {
            key: MASK
            if isinstance(key, str) and SECRET_KEYS.search(key) and item not in (None, "")
            else scrub(item, secrets)
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple)):
        return type(value)(scrub(item, secrets) for item in value)
    return value
