"""Events, classes and exams, however they arrived."""

from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

from ..db.database import connect


def to_utc(moment: datetime, zone: ZoneInfo) -> str:
    """Timed commitments are stored in UTC. A time without a zone is the user's own."""
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=zone)
    return moment.astimezone(UTC).isoformat(timespec="seconds")


def day_range(start: date, end: date) -> tuple[str, str]:
    """All-day entries are dates, not moments, so they are never shifted between zones."""
    end = max(end, start + timedelta(days=1))
    return f"{start.isoformat()}T00:00:00", f"{end.isoformat()}T00:00:00"


def add(db, user_id: int, entry: dict, source: str, import_id: int | None = None) -> bool:
    """Insert unless this source already has it. True when a row was added."""
    return bool(
        db.execute(
            """INSERT OR IGNORE INTO commitments
                   (user_id, title, starts_at, ends_at, all_day, kind, source, group_name, import_id)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                user_id,
                entry["title"][:200],
                entry["starts_at"],
                entry["ends_at"],
                int(entry.get("all_day", False)),
                entry.get("kind", "event"),
                source,
                entry.get("group_name"),
                import_id,
            ),
        ).rowcount
    )


def for_user(path: str, user_id: int, zone: ZoneInfo) -> list[dict]:
    """Commitments in the user's local time; the same event from two sources appears once."""
    with connect(path) as db:
        rows = db.execute(
            """SELECT title, starts_at, ends_at, all_day, MAX(kind) AS kind, MAX(group_name) AS group_name
               FROM commitments WHERE user_id = ?
               GROUP BY title, starts_at, ends_at, all_day ORDER BY starts_at, title""",
            (user_id,),
        ).fetchall()
    found = []
    for row in rows:
        entry = dict(row)
        for key in ("starts_at", "ends_at"):
            moment = datetime.fromisoformat(entry[key])
            if not entry["all_day"]:
                moment = moment.astimezone(zone).replace(tzinfo=None)
            entry[key] = moment
        found.append(entry)
    return found


def clashes(entries: list[dict]) -> list[str]:
    """Pairs of timed commitments that overlap. `entries` must be sorted by start."""
    timed = [e for e in entries if not e["all_day"]]
    found = []
    for index, first in enumerate(timed):
        for second in timed[index + 1 :]:
            if second["starts_at"] >= first["ends_at"]:
                break
            found.append(f"{first['title']} and {second['title']} ({first['starts_at']:%a %d %b})")
    return list(dict.fromkeys(found))[:10]
