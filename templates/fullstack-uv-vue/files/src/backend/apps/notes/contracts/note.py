"""The notes' boundary models: what the entry points take and give back, and the failure they may meet."""

from pydantic import BaseModel, Field


class NewNote(BaseModel):
    text: str = Field(min_length=1, max_length=500)


class NoteView(BaseModel):
    id: int
    text: str


class NotesUnavailableError(Exception):
    """The notes cannot be reached now (no database settings, or no answer); the message says why."""
