"""The notes' API errors (docs/adr/0009)."""

from core.errors import define

NOTES_UNAVAILABLE = define("notes_unavailable", 503, "The notes cannot be reached now.", retryable=True)
