from typing import Literal
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile

from ..core.auth import current_user, require_app_header
from ..schemas.imports import ImportConfirmation
from ..services import imports
from ..services import profile as profiles

router = APIRouter(prefix="/v1/imports", dependencies=[Depends(require_app_header)])


def _zone(request: Request, user_id: int) -> ZoneInfo:
    profile = profiles.get(request.app.state.settings.database_path, user_id)
    return ZoneInfo(profile["timezone"] if profile else "UTC")


@router.post("/calendar", status_code=201)
def calendar_file(request: Request, file: UploadFile = File(), user: dict = Depends(current_user)) -> dict:
    data = file.file.read(imports.MAX_BYTES + 1)
    path = request.app.state.settings.database_path
    return imports.read_calendar_file(path, user["id"], data, _zone(request, user["id"]))


@router.post("/timetable", status_code=201)
def timetable(
    request: Request,
    kind: Literal["class", "exam"] = Form(),
    file: UploadFile | None = File(default=None),
    text: str = Form(default="", max_length=20_000),
    user: dict = Depends(current_user),
) -> dict:
    data = file.file.read(imports.MAX_BYTES + 1) if file else None
    path = request.app.state.settings.database_path
    return imports.read_timetable(path, request.app.state.llm, user["id"], kind, data, text)


@router.post("/{import_id}/confirm", status_code=201)
def confirm(
    import_id: int, body: ImportConfirmation, request: Request, user: dict = Depends(current_user)
) -> dict:
    path = request.app.state.settings.database_path
    return imports.confirm(path, user["id"], import_id, body, _zone(request, user["id"]))


@router.delete("/{import_id}", status_code=204)
def remove(import_id: int, request: Request, user: dict = Depends(current_user)) -> None:
    imports.remove(request.app.state.settings.database_path, user["id"], import_id)
