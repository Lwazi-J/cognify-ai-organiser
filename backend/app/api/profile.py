from fastapi import APIRouter, Depends, Request

from ..core.auth import current_user, require_app_header
from ..schemas.profile import Profile
from ..services import profile

router = APIRouter(prefix="/v1/profile")


@router.get("")
def read(request: Request, user: dict = Depends(current_user)) -> dict | None:
    return profile.get(request.app.state.settings.database_path, user["id"])


@router.put("", dependencies=[Depends(require_app_header)])
def save(body: Profile, request: Request, user: dict = Depends(current_user)) -> dict:
    return profile.save(request.app.state.settings.database_path, user["id"], body)
