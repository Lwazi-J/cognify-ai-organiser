from fastapi import APIRouter, Depends, Request

from ..auth import current_user, require_app_header
from ..models import TaskChange, TaskFields
from ..services import tasks

router = APIRouter(prefix="/v1/tasks")
writes = [Depends(require_app_header)]


@router.get("")
def list_tasks(request: Request, user: dict = Depends(current_user)) -> list[dict]:
    return tasks.list_all(request.app.state.settings.database_path, user["id"])


@router.post("", status_code=201, dependencies=writes)
def add_task(body: TaskFields, request: Request, user: dict = Depends(current_user)) -> dict:
    return tasks.add(request.app.state.settings.database_path, user["id"], body)


@router.patch("/{task_id}", dependencies=writes)
def change_task(
    task_id: int, body: TaskChange, request: Request, user: dict = Depends(current_user)
) -> dict:
    return tasks.change(request.app.state.settings.database_path, user["id"], task_id, body)
