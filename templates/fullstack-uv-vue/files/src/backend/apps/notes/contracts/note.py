"""The notes' boundary models: what the entry points take and give back, and the failure they may meet."""

from pydantic import BaseModel, Field
{{#contract}}

from apps.notes.contracts.errors import NOTES_UNAVAILABLE
from core.errors import AppError
{{/contract}}


class NewNote(BaseModel):
    text: str = Field(min_length=1, max_length=500)


class NoteView(BaseModel):
    id: int
    text: str


{{^contract}}
class NotesUnavailableError(Exception):
    """The notes cannot be reached now (no database settings, or no answer); the message says why."""
{{/contract}}
{{#contract}}
class NotesUnavailableError(AppError):
    """The notes cannot be reached now (no database settings, or no answer); the message says why, for the log: the
    API answers notes_unavailable."""

    definition = NOTES_UNAVAILABLE
{{/contract}}
