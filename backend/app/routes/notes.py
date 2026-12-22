from fastapi import APIRouter, Depends, Request

from ..auth import current_user, require_app_header
from ..models import Confirmation, NewNote
from ..services import notes

router = APIRouter(prefix="/v1/notes", dependencies=[Depends(require_app_header)])


@router.post("", status_code=201)
def add_note(note: NewNote, request: Request, user: dict = Depends(current_user)) -> dict:
    path = request.app.state.settings.database_path
    note_id = notes.save(path, user["id"], note)
    return notes.extract(path, request.app.state.llm, user, note_id)


@router.post("/{note_id}/extract")
def retry(note_id: int, request: Request, user: dict = Depends(current_user)) -> dict:
    path = request.app.state.settings.database_path
    return notes.extract(path, request.app.state.llm, user, note_id)


@router.post("/{note_id}/confirm", status_code=201)
def confirm(
    note_id: int, body: Confirmation, request: Request, user: dict = Depends(current_user)
) -> list[dict]:
    return notes.confirm(request.app.state.settings.database_path, user["id"], note_id, body)
