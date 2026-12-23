"""Read-only Google Calendar. Cognify never writes to it."""

import logging
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

import httpx
from cryptography.fernet import Fernet, InvalidToken

from ..core.auth import TOKEN_URL
from ..core.config import Settings
from ..core.errors import ApiError
from ..db.database import connect
from . import commitments, imports
from . import profile as profiles

EVENTS_URL = "https://www.googleapis.com/calendar/v3/calendars/primary/events"
# How far back and ahead Google is read. Events older than this are kept as they were last read.
DAYS_BACK, DAYS_AHEAD = 60, 60
log = logging.getLogger("cognify")


class Revoked(Exception):
    """Google no longer accepts the stored permission."""


class ApiOff(Exception):
    """The Calendar API is not switched on for the Google Cloud project."""


def access_token(settings: Settings, refresh_token: str) -> str:
    response = httpx.post(
        TOKEN_URL,
        data={
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "client_id": settings.google_client_id,
            "client_secret": settings.google_client_secret,
        },
        timeout=15,
    )
    if response.status_code == 400 and "invalid_grant" in response.text:
        raise Revoked
    response.raise_for_status()
    return response.json()["access_token"]


def list_events(token: str, time_min: str, time_max: str) -> list[dict]:
    """Every page of the user's events, with repeats expanded by Google."""
    events, page = [], None
    params = {"singleEvents": "true", "timeMin": time_min, "timeMax": time_max, "maxResults": 2500}
    with httpx.Client(timeout=20, headers={"Authorization": f"Bearer {token}"}) as client:
        while True:
            response = client.get(EVENTS_URL, params={**params, **({"pageToken": page} if page else {})})
            if response.status_code == 401:
                raise Revoked
            if response.status_code == 403 and (
                "accessNotConfigured" in response.text or "SERVICE_DISABLED" in response.text
            ):
                raise ApiOff
            response.raise_for_status()
            data = response.json()
            events += data.get("items", [])
            page = data.get("nextPageToken")
            if not page:
                return events


def _entry(event: dict, zone: ZoneInfo) -> dict | None:
    if event.get("status") == "cancelled":
        return None
    if any(a.get("self") and a.get("responseStatus") == "declined" for a in event.get("attendees", [])):
        return None
    start, end = event.get("start", {}), event.get("end", {})
    title = event.get("summary") or "Busy"
    if "date" in start:
        first, last = date.fromisoformat(start["date"]), date.fromisoformat(end["date"])
        starts_at, ends_at = commitments.day_range(first, last)
        return {"title": title, "starts_at": starts_at, "ends_at": ends_at, "all_day": True}
    if "dateTime" not in start or "dateTime" not in end:
        return None
    return {
        "title": title,
        "starts_at": commitments.to_utc(datetime.fromisoformat(start["dateTime"]), zone),
        "ends_at": commitments.to_utc(datetime.fromisoformat(end["dateTime"]), zone),
    }


def status(path: str, user_id: int) -> dict:
    profile = profiles.get(path, user_id)
    zone = ZoneInfo(profile["timezone"] if profile else "UTC")
    with connect(path) as db:
        row = db.execute(
            "SELECT calendar_granted, last_read_at FROM google_tokens WHERE user_id = ?", (user_id,)
        ).fetchone()
    now = datetime.now(zone).replace(tzinfo=None)
    upcoming = [e for e in commitments.for_user(path, user_id, zone) if e["ends_at"] > now]
    return {
        "connected": bool(row and row["calendar_granted"]),
        "last_read_at": row["last_read_at"] if row else None,
        "upcoming": upcoming[:60],
        "clashes": commitments.clashes(upcoming),
        "imports": imports.saved(path, user_id),
    }


def refresh(settings: Settings, user_id: int) -> dict:
    """Replace the stored Google events. On any failure the earlier ones are kept."""
    path = settings.database_path
    reconnect = ApiError(403, "calendar_not_connected", "Cognify cannot read your calendar. Reconnect it.")
    with connect(path) as db:
        row = db.execute(
            "SELECT refresh_token_enc, calendar_granted FROM google_tokens WHERE user_id = ?", (user_id,)
        ).fetchone()
    if not row or not row["calendar_granted"] or not row["refresh_token_enc"]:
        raise reconnect

    now = datetime.now(UTC).replace(microsecond=0)
    since = (now - timedelta(days=DAYS_BACK)).isoformat()
    try:
        refresh_token = Fernet(settings.token_key).decrypt(row["refresh_token_enc"]).decode()
        token = access_token(settings, refresh_token)
        events = list_events(token, since, (now + timedelta(days=DAYS_AHEAD)).isoformat())
    except (Revoked, InvalidToken) as failure:
        with connect(path) as db:
            db.execute("UPDATE google_tokens SET calendar_granted = 0 WHERE user_id = ?", (user_id,))
        raise reconnect from failure
    except ApiOff as failure:
        message = "Turn on the Google Calendar API in your Google Cloud project, then refresh."
        raise ApiError(502, "calendar_api_off", message) from failure
    except Exception as failure:  # network or an unexpected answer from Google
        log.warning("calendar read failed: %s", type(failure).__name__)
        raise ApiError(502, "google_failed", "Google Calendar could not be read. Try again.") from failure

    profile = profiles.get(path, user_id)
    zone = ZoneInfo(profile["timezone"] if profile else "UTC")
    entries = [entry for event in events if (entry := _entry(event, zone))]
    with connect(path) as db:
        # Only what was read again is replaced, so older events stay for past weeks.
        db.execute(
            "DELETE FROM commitments WHERE user_id = ? AND source = 'google' AND ends_at > ?",
            (user_id, since),
        )
        for entry in entries:
            commitments.add(db, user_id, entry, "google")
        db.execute("UPDATE google_tokens SET last_read_at = ? WHERE user_id = ?", (now.isoformat(), user_id))
    return status(path, user_id)
