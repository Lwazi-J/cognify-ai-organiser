"""Application factory: session, request ID, errors and the built web app."""

import logging
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from .api import calendar, imports, notes, plan, profile, questions, tasks
from .core import auth
from .core.config import BACKEND_DIR, Settings, load_settings
from .core.errors import ApiError
from .db.database import init_db
from .llm.client import GeminiClient
from .services.notes import fail_interrupted

WEB_DIST = BACKEND_DIR.parent / "frontend" / "dist"

log = logging.getLogger("cognify")


def error_response(request: Request, error: ApiError) -> JSONResponse:
    return JSONResponse(
        status_code=error.status,
        content={
            "error": {
                "code": error.code,
                "message": error.message,
                "field": error.field,
                "request_id": request.state.request_id,
                **error.extra,
            }
        },
    )


def invalid_request(request: Request, error: RequestValidationError) -> JSONResponse:
    first = error.errors()[0]
    field = ".".join(str(part) for part in first["loc"][1:])
    prefix = f"{field}: " if field else ""
    message = first["msg"].removeprefix("Value error, ")
    return error_response(request, ApiError(422, "invalid_field", f"{prefix}{message}", field or None))


def create_app(settings: Settings | None = None) -> FastAPI:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    settings = settings or load_settings()
    init_db(settings.database_path)
    fail_interrupted(settings.database_path)

    app = FastAPI(title="Cognify")
    app.state.settings = settings
    app.state.llm = GeminiClient(settings)

    @app.middleware("http")
    async def request_log(request: Request, call_next):
        request.state.request_id = uuid.uuid4().hex
        started = time.perf_counter()
        response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.request_id
        # Path only: the query string of the sign-in return holds a one-time code.
        log.info(
            "%s %s %s %s %.0fms",
            request.state.request_id,
            request.method,
            request.url.path,
            response.status_code,
            (time.perf_counter() - started) * 1000,
        )
        return response

    app.add_middleware(
        SessionMiddleware,
        secret_key=settings.session_secret,
        same_site="lax",
        https_only=settings.base_url.startswith("https://"),
    )
    app.add_exception_handler(ApiError, error_response)
    app.add_exception_handler(RequestValidationError, invalid_request)
    app.include_router(auth.router)
    app.include_router(notes.router)
    app.include_router(tasks.router)
    app.include_router(profile.router)
    app.include_router(plan.router)
    app.include_router(calendar.router)
    app.include_router(imports.router)
    app.include_router(questions.router)

    if WEB_DIST.is_dir():
        app.mount("/", StaticFiles(directory=WEB_DIST, html=True), name="web")
    return app
