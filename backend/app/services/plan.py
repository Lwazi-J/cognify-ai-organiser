"""Load what the planner needs and convert stored times to the user's time zone."""

from datetime import UTC, datetime
from zoneinfo import ZoneInfo

from .. import planner
from ..core.errors import ApiError
from . import commitments, tasks
from . import profile as profiles


def _inputs(path: str, user_id: int) -> tuple:
    """Tasks, commitments, profile and the time now, all in the user's time zone."""
    profile = profiles.get(path, user_id)
    if not profile:
        raise ApiError(409, "no_profile", "Set up your week first.")
    zone = ZoneInfo(profile["timezone"])
    entries = commitments.for_user(path, user_id, zone)
    now = datetime.now(zone).replace(tzinfo=None, second=0, microsecond=0)
    items = tasks.list_all(path, user_id)
    for task in items:
        # Stored in UTC; the week view needs the user's own date.
        done = task["completed_at"]
        task["done_on"] = (
            datetime.fromisoformat(done).replace(tzinfo=UTC).astimezone(zone).date() if done else None
        )
    return items, entries, profile, now


def today(path: str, user_id: int) -> dict:
    items, entries, profile, now = _inputs(path, user_id)
    plan = planner.plan(items, entries, profile, now)
    plan["all_day"] = [
        e["title"]
        for e in entries
        if e["all_day"] and e["starts_at"].date() <= now.date() < e["ends_at"].date()
    ]
    return plan


def week(path: str, user_id: int, offset: int = 0) -> dict:
    return planner.week(*_inputs(path, user_id), offset)
