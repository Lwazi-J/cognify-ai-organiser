from fastapi import APIRouter, BackgroundTasks, Depends, Request

from ..core.auth import current_user, require_app_header
from ..schemas.notes import Confirmation, NewNote
from ..services import notes

router = APIRouter(prefix="/v1/notes")
writes = [Depends(require_app_header)]


@router.post("", status_code=202, dependencies=writes)
def add_note(
    note: NewNote, request: Request, later: BackgroundTasks, user: dict = Depends(current_user)
) -> dict:
    path = request.app.state.settings.database_path
    note_id = notes.save(path, user["id"], note)
    later.add_task(notes.read, path, request.app.state.llm, user, note_id)
    return {"id": note_id}


@router.get("")
def list_notes(request: Request, user: dict = Depends(current_user)) -> list[dict]:
    return notes.list_all(request.app.state.settings.database_path, user["id"])


@router.get("/{note_id}")
def read_note(note_id: int, request: Request, user: dict = Depends(current_user)) -> dict:
    return notes.get(request.app.state.settings.database_path, user["id"], note_id)


@router.delete("/{note_id}", status_code=204, dependencies=writes)
def delete_note(note_id: int, request: Request, user: dict = Depends(current_user)) -> None:
    notes.delete(request.app.state.settings.database_path, user["id"], note_id)


@router.get("/{note_id}/reading")
def reading(note_id: int, request: Request, user: dict = Depends(current_user)) -> dict:
    return notes.progress(request.app.state.settings.database_path, user["id"], note_id)


@router.post("/{note_id}/extract", status_code=202, dependencies=writes)
def retry(note_id: int, request: Request, later: BackgroundTasks, user: dict = Depends(current_user)) -> dict:
    path = request.app.state.settings.database_path
    notes.claim(path, user["id"], note_id)
    later.add_task(notes.read, path, request.app.state.llm, user, note_id)
    return {"id": note_id}


@router.post("/{note_id}/confirm", status_code=201, dependencies=writes)
def confirm(
    note_id: int, body: Confirmation, request: Request, user: dict = Depends(current_user)
) -> list[dict]:
    return notes.confirm(request.app.state.settings.database_path, user["id"], note_id, body)
