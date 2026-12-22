from fastapi import APIRouter, Depends, Request

from ..auth import current_user
from ..services import plan

router = APIRouter(prefix="/v1/plan")


@router.get("/today")
def today(request: Request, user: dict = Depends(current_user)) -> dict:
    return plan.today(request.app.state.settings.database_path, user["id"])


@router.get("/week")
def week(request: Request, user: dict = Depends(current_user)) -> dict:
    return plan.week(request.app.state.settings.database_path, user["id"])
