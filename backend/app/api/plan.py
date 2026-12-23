from fastapi import APIRouter, Depends, Query, Request

from ..core.auth import current_user
from ..services import plan

router = APIRouter(prefix="/v1/plan")


@router.get("/today")
def today(request: Request, user: dict = Depends(current_user)) -> dict:
    return plan.today(request.app.state.settings.database_path, user["id"])


@router.get("/week")
def week(
    request: Request,
    # Google events are read 60 days ahead, so about eight weeks.
    offset: int = Query(default=0, ge=-52, le=8),
    user: dict = Depends(current_user),
) -> dict:
    return plan.week(request.app.state.settings.database_path, user["id"], offset)
