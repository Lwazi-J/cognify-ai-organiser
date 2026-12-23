from fastapi import APIRouter, Depends, Request

from ..core.auth import current_user, require_app_header
from ..services import calendar

router = APIRouter(prefix="/v1/calendar")


@router.get("")
def status(request: Request, user: dict = Depends(current_user)) -> dict:
    return calendar.status(request.app.state.settings.database_path, user["id"])


@router.post("/refresh", dependencies=[Depends(require_app_header)])
def refresh(request: Request, user: dict = Depends(current_user)) -> dict:
    return calendar.refresh(request.app.state.settings, user["id"])
