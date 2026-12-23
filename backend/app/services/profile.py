"""The user's week: what they do and when."""

from ..db.database import connect
from ..schemas.profile import Profile


def get(path: str, user_id: int) -> dict | None:
    with connect(path) as db:
        row = db.execute("SELECT * FROM profiles WHERE user_id = ?", (user_id,)).fetchone()
    if not row:
        return None
    profile = dict(row)
    del profile["user_id"]
    profile["work_days"] = [int(day) for day in profile["work_days"].split(",") if day]
    return profile


def save(path: str, user_id: int, profile: Profile) -> dict:
    values = profile.model_dump()
    values["work_days"] = ",".join(str(day) for day in values["work_days"])
    # Column names come from the Profile fields only; values are bound.
    columns = ", ".join(values)
    marks = ", ".join("?" for _ in values)
    updates = ", ".join(f"{name} = excluded.{name}" for name in values)
    with connect(path) as db:
        db.execute(
            f"""INSERT INTO profiles (user_id, {columns}) VALUES (?, {marks})
                ON CONFLICT (user_id) DO UPDATE SET {updates}""",
            (user_id, *values.values()),
        )
    return get(path, user_id)
