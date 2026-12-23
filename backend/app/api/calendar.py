from datetime import date

from fastapi import APIRouter, Depends, Query, Request

from ..core.auth import current_user, require_app_header
from ..services import calendar

router = APIRouter(prefix="/v1/calendar")


@router.get("")
def status(request: Request, user: dict = Depends(current_user)) -> dict:
    return calendar.status(request.app.state.settings.database_path, user["id"])


@router.get("/entries")
def entries(
    request: Request,
    first: date = Query(alias="from"),
    last: date = Query(alias="to"),
    user: dict = Depends(current_user),
) -> list[dict]:
    return calendar.entries(request.app.state.settings.database_path, user["id"], first, last)


@router.post("/refresh", dependencies=[Depends(require_app_header)])
def refresh(request: Request, user: dict = Depends(current_user)) -> dict:
    return calendar.refresh(request.app.state.settings, user["id"])
