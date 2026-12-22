"""Load what the planner needs and convert stored times to the user's time zone."""

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from .. import planner
from ..db import connect
from ..errors import ApiError
from . import profile as profiles
from . import tasks


def _local(value: str, zone: ZoneInfo) -> datetime:
    moment = datetime.fromisoformat(value)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(zone).replace(tzinfo=None)


def today(path: str, user_id: int) -> dict:
    profile = profiles.get(path, user_id)
    if not profile:
        raise ApiError(409, "no_profile", "Set up your week first.")
    zone = ZoneInfo(profile["timezone"])
    with connect(path) as db:
        rows = db.execute("SELECT * FROM commitments WHERE user_id = ?", (user_id,)).fetchall()
    commitments = [
        {**dict(row), "starts_at": _local(row["starts_at"], zone), "ends_at": _local(row["ends_at"], zone)}
        for row in rows
    ]
    now = datetime.now(zone).replace(tzinfo=None, second=0, microsecond=0)
    return planner.plan(tasks.list_all(path, user_id), commitments, profile, now)
