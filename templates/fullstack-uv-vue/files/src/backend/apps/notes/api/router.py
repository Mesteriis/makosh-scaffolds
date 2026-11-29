"""POST and GET /api/v1/notes; 503 with the reason when the database is not there."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException

from apps.notes.application.services import NotesUnitOfWorkFactory, add_note, latest_notes
from apps.notes.contracts.note import NewNote, NotesUnavailableError, NoteView
from apps.notes.infrastructure.repository import SqlNotesUnitOfWork

router = APIRouter(prefix="/notes", tags=["notes"])
UNAVAILABLE: dict[int | str, dict[str, Any]] = {
    503: {"description": "The database is not configured or does not answer"}
}


def unit_of_work() -> NotesUnitOfWorkFactory:
    """The unit of work the routes use; tests put a fake in its place (app.dependency_overrides)."""
    return SqlNotesUnitOfWork


Unit = Annotated[NotesUnitOfWorkFactory, Depends(unit_of_work)]


@router.post("", status_code=201, responses=UNAVAILABLE)
async def create_note(note: NewNote, unit: Unit) -> NoteView:
    try:
        return await add_note(unit, note)
    except NotesUnavailableError as error:
        raise HTTPException(status_code=503, detail=str(error)) from None


@router.get("", responses=UNAVAILABLE)
async def list_notes(unit: Unit) -> list[NoteView]:
    try:
        return await latest_notes(unit, limit=20)
    except NotesUnavailableError as error:
        raise HTTPException(status_code=503, detail=str(error)) from None
