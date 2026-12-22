"""Google sign-in (authorisation code flow with state and PKCE), session, current user."""

import base64
import hashlib
import logging
import secrets
from urllib.parse import urlencode

import httpx
from cryptography.fernet import Fernet
from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import RedirectResponse
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token

from .config import Settings
from .db import connect
from .errors import ApiError

AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
CALENDAR_SCOPE = "https://www.googleapis.com/auth/calendar.events.readonly"
SCOPES = ["openid", "email", "profile", CALENDAR_SCOPE]

log = logging.getLogger("cognify")
router = APIRouter()


def pkce_challenge(verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode()).digest()
    return base64.urlsafe_b64encode(digest).decode().rstrip("=")


def exchange_code(settings: Settings, code: str, verifier: str) -> dict:
    response = httpx.post(
        TOKEN_URL,
        data={
            "grant_type": "authorization_code",
            "code": code,
            "code_verifier": verifier,
            "client_id": settings.google_client_id,
            "client_secret": settings.google_client_secret,
            "redirect_uri": settings.redirect_uri,
        },
        timeout=15,
    )
    response.raise_for_status()
    return response.json()


def verify_identity(settings: Settings, token: str) -> dict:
    """Check Google's signature, audience and expiry, and return the claims."""
    return id_token.verify_oauth2_token(
        token, google_requests.Request(), settings.google_client_id, clock_skew_in_seconds=10
    )


def save_sign_in(settings: Settings, claims: dict, tokens: dict) -> int:
    granted = CALENDAR_SCOPE in tokens.get("scope", "").split()
    refresh_token = tokens.get("refresh_token")
    encrypted = (
        Fernet(settings.token_key).encrypt(refresh_token.encode())
        if granted and refresh_token
        else None
    )
    with connect(settings.database_path) as db:
        user_id = db.execute(
            """INSERT INTO users (google_sub, email, name) VALUES (?, ?, ?)
               ON CONFLICT (google_sub) DO UPDATE SET email = excluded.email, name = excluded.name
               RETURNING id""",
            (claims["sub"], claims["email"], claims.get("name") or claims["email"]),
        ).fetchone()["id"]
        # A declined calendar permission clears any earlier token.
        db.execute(
            """INSERT INTO google_tokens (user_id, refresh_token_enc, calendar_granted)
               VALUES (?, ?, ?)
               ON CONFLICT (user_id) DO UPDATE SET
                   calendar_granted = excluded.calendar_granted,
                   refresh_token_enc = CASE WHEN excluded.calendar_granted = 0 THEN NULL
                       ELSE COALESCE(excluded.refresh_token_enc, refresh_token_enc) END""",
            (user_id, encrypted, int(granted)),
        )
    return user_id


def current_user(request: Request) -> dict:
    """The signed-in user. The ID comes from the session, never from the request."""
    user_id = request.session.get("user_id")
    if user_id is not None:
        with connect(request.app.state.settings.database_path) as db:
            row = db.execute(
                """SELECT u.id, u.email, u.name, COALESCE(t.calendar_granted, 0) AS calendar_granted
                   FROM users u LEFT JOIN google_tokens t ON t.user_id = u.id
                   WHERE u.id = ?""",
                (user_id,),
            ).fetchone()
        if row:
            return dict(row)
    raise ApiError(401, "not_signed_in", "Sign in to continue.")


def require_app_header(request: Request) -> None:
    """Writes must carry a header that a cross-site form cannot send."""
    if request.headers.get("X-Cognify") != "1":
        raise ApiError(403, "missing_header", "This request did not come from Cognify.")


@router.get("/auth/login")
def login(request: Request) -> RedirectResponse:
    settings: Settings = request.app.state.settings
    if not settings.google_configured:
        return RedirectResponse("/?error=not_configured", status_code=302)
    state = secrets.token_urlsafe(24)
    verifier = secrets.token_urlsafe(64)
    request.session.clear()
    request.session["oauth"] = {"state": state, "verifier": verifier}
    query = urlencode(
        {
            "client_id": settings.google_client_id,
            "redirect_uri": settings.redirect_uri,
            "response_type": "code",
            "scope": " ".join(SCOPES),
            "state": state,
            "code_challenge": pkce_challenge(verifier),
            "code_challenge_method": "S256",
            "access_type": "offline",
            "prompt": "consent",
        }
    )
    return RedirectResponse(f"{AUTH_URL}?{query}", status_code=302)


@router.get("/auth/callback")
def callback(
    request: Request, code: str = "", state: str = "", error: str = ""
) -> RedirectResponse:
    settings: Settings = request.app.state.settings
    pending = request.session.pop("oauth", None)
    if error:
        return RedirectResponse("/?error=cancelled", status_code=302)
    if not code or not pending or not secrets.compare_digest(state.encode(), pending["state"].encode()):
        return RedirectResponse("/?error=failed", status_code=302)
    try:
        tokens = exchange_code(settings, code, pending["verifier"])
        claims = verify_identity(settings, tokens["id_token"])
        if not claims.get("email_verified"):
            return RedirectResponse("/?error=failed", status_code=302)
        user_id = save_sign_in(settings, claims, tokens)
    except Exception as failure:  # any Google or token problem ends the sign-in
        # The type only: exception text can contain codes or tokens.
        log.warning("sign-in failed: %s", type(failure).__name__)
        return RedirectResponse("/?error=failed", status_code=302)
    request.session.clear()
    request.session["user_id"] = user_id
    return RedirectResponse("/", status_code=302)


@router.post("/auth/logout", status_code=204, dependencies=[Depends(require_app_header)])
def logout(request: Request) -> Response:
    request.session.clear()
    return Response(status_code=204)


@router.get("/v1/me")
def me(user: dict = Depends(current_user)) -> dict:
    return {
        "name": user["name"],
        "email": user["email"],
        "calendar_granted": bool(user["calendar_granted"]),
    }
