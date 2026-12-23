from fastapi import APIRouter, Depends, Request

from ..core.auth import current_user, require_app_header
from ..schemas.questions import Question
from ..services import ask

router = APIRouter(prefix="/v1/questions", dependencies=[Depends(require_app_header)])


@router.post("")
def question(body: Question, request: Request, user: dict = Depends(current_user)) -> dict:
    state = request.app.state
    return ask.answer(state.settings.database_path, state.llm, user["id"], body.question)
