"""Load what the planner needs and convert stored times to the user's time zone."""

from datetime import datetime
from zoneinfo import ZoneInfo

from .. import planner
from ..errors import ApiError
from . import commitments, tasks
from . import profile as profiles


def today(path: str, user_id: int) -> dict:
    profile = profiles.get(path, user_id)
    if not profile:
        raise ApiError(409, "no_profile", "Set up your week first.")
    zone = ZoneInfo(profile["timezone"])
    entries = commitments.for_user(path, user_id, zone)
    now = datetime.now(zone).replace(tzinfo=None, second=0, microsecond=0)
    plan = planner.plan(tasks.list_all(path, user_id), entries, profile, now)
    plan["all_day"] = [
        e["title"]
        for e in entries
        if e["all_day"] and e["starts_at"].date() <= now.date() < e["ends_at"].date()
    ]
    return plan
