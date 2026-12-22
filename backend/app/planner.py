"""Planning rules (LLD section 3.3). No database, network or clock: everything is passed in.

All datetimes are the user's local time without a time zone.
"""

from datetime import date, datetime, time, timedelta

DEFAULT_WAKE = time(7, 0)
PRIORITY = {"high": 0, "medium": 1, "low": 2}
HOUR = timedelta(hours=1)


def _at(day: date, clock: str) -> datetime:
    return datetime.combine(day, time.fromisoformat(clock))


def _shifts(profile: dict, today: date) -> list[tuple[datetime, datetime]]:
    """Working hours from yesterday to three days ahead. A shift may cross midnight."""
    if profile["kind"] == "student":
        return []
    shifts = []
    for offset in range(-2, 4):
        day = today + timedelta(days=offset)
        if day.weekday() not in profile["work_days"]:
            continue
        start, end = _at(day, profile["work_start"]), _at(day, profile["work_end"])
        if end <= start:
            end += timedelta(days=1)
        shifts.append((start, end))
    return shifts


def _sleeps(profile: dict, commitments: list, shifts: list, today: date) -> list[dict]:
    """One sleep for each morning (or day after a night shift) around today."""
    starts = [(c["starts_at"], c["title"]) for c in commitments if not c["all_day"]]
    starts += [(start, "work") for start, _ in shifts]
    sleeps = []
    for offset in range(-1, 4):
        morning = today + timedelta(days=offset)
        night_end = next((end for start, end in shifts if start.date() < end.date() == morning), None)
        if night_end:
            bed = night_end + profile["travel_hours"] * HOUR
            sleeps.append(
                {
                    "bed": bed,
                    "wake": bed + profile["sleep_hours"] * HOUR,
                    "default": False,
                    "night": True,
                    "first": None,
                }
            )
            continue
        first = min((s for s in starts if s[0].date() == morning), default=None)
        wake = datetime.combine(morning, DEFAULT_WAKE)
        if first:
            wake = min(wake, first[0] - profile["ready_hours"] * HOUR)
        sleeps.append(
            {
                "bed": wake - profile["sleep_hours"] * HOUR,
                "wake": wake,
                "default": first is None,
                "night": False,
                "first": {"title": first[1], "at": first[0]} if first else None,
            }
        )
    return sorted(sleeps, key=lambda s: s["bed"])


def _subtract(intervals: list, busy: list) -> list:
    for busy_start, busy_end in busy:
        remaining = []
        for start, end in intervals:
            if busy_end <= start or busy_start >= end:
                remaining.append((start, end))
                continue
            if start < busy_start:
                remaining.append((start, busy_start))
            if busy_end < end:
                remaining.append((busy_end, end))
        intervals = remaining
    return intervals


def _band(task: dict, now: datetime, exams: list) -> tuple[int, str]:
    """The ranking band and the reason shown to the user."""
    due = date.fromisoformat(task["due_at"][:10]) if task["due_at"] else None
    days = (due - now.date()).days if due else None
    if days is not None and days < 0:
        return 0, f"Overdue by {-days} day{'s' if days < -1 else ''}"
    if days == 0:
        return 1, "Due today"
    group = (task["group_name"] or "").lower()
    for exam in exams:
        away = (exam["starts_at"].date() - now.date()).days
        if group and (exam["group_name"] or "").lower() == group and 0 <= away <= 7:
            return 2, f"Exam on {exam['starts_at']:%A}"
    if days is not None and days <= 2:
        return 2, "Due tomorrow" if days == 1 else "Due in 2 days"
    if days is not None:
        return 3, f"Due {due.day} {due:%b}"
    return 4, "No due date"


def rank(tasks: list, now: datetime, commitments: list) -> list[dict]:
    """The user's open tasks in the order to do them."""
    exams = [c for c in commitments if c["kind"] == "exam"]
    ranked = []
    for task in tasks:
        if task["status"] != "open" or not task["is_mine"]:
            continue
        band, reason = _band(task, now, exams)
        if task["priority"] == "high":
            reason += " · high priority"
        ranked.append({**task, "band": band, "reason": reason})
    ranked.sort(
        key=lambda t: (
            t["band"],
            PRIORITY[t["priority"]],
            t["due_at"] is None,
            t["due_at"] or "",
            t["created_at"],
            t["id"],
        )
    )
    return ranked


def plan(tasks: list, commitments: list, profile: dict, now: datetime) -> dict:
    """The plan from now to the next sleep."""
    today = now.date()
    shifts = _shifts(profile, today)
    sleeps = _sleeps(profile, commitments, shifts, today)
    sleep = next(s for s in sleeps if s["wake"] > now)
    passed = sleep["bed"] <= now
    end = now if passed else sleep["bed"]

    window = [(now, end)] if end > now else []
    timed = [c for c in commitments if not c["all_day"]]
    busy = [(c["starts_at"], c["ends_at"]) for c in timed]
    blocked = list(busy)
    for start, finish in shifts:
        night = start.date() < finish.date()
        after = profile["travel_hours"] * HOUR if night else timedelta()
        blocked.append((start - profile["ready_hours"] * HOUR, finish + after))
    own_time = _subtract(window, blocked)
    work_time = _subtract(
        [(max(a, c), min(b, d)) for a, b in window for c, d in shifts if max(a, c) < min(b, d)],
        busy,
    )
    if profile["kind"] == "student":
        own_time = _subtract(window, busy)
    free = {"own": own_time, "work": work_time}
    hours = {name: sum((b - a) / HOUR for a, b in slots) for name, slots in free.items()}

    ranked = rank(tasks, now, commitments)
    blocks = []
    for task in ranked:
        pool = "work" if profile["kind"] != "student" and task["category"] == "work" else "own"
        needed = (task["estimate_hours"] or 1) * HOUR
        deadline = None
        if task["due_at"] and task["band"] != 0:
            deadline = datetime.combine(date.fromisoformat(task["due_at"][:10]), time()) + timedelta(days=1)
        used = []
        for start, finish in free[pool]:
            if deadline:
                finish = min(finish, deadline)
            take = min(needed, finish - start)
            if take <= timedelta():
                continue
            used.append((start, start + take))
            needed -= take
            if not needed:
                break
        free[pool] = _subtract(free[pool], used)
        task["fits"] = not needed
        task["waits_for_work"] = bool(needed) and pool == "work" and not hours["work"]
        task["hours_left_over"] = round(needed / HOUR, 2)
        blocks += [
            {
                "start": a,
                "end": b,
                "kind": "task",
                "title": task["title"],
                "category": task["category"],
                "task_id": task["id"],
            }
            for a, b in used
        ]

    day_end = max(end, datetime.combine(today, time()) + timedelta(days=1))
    fixed = [
        {"start": c["starts_at"], "end": c["ends_at"], "kind": c["kind"], "title": c["title"]}
        for c in timed
        if c["ends_at"] > now and c["starts_at"] < day_end
    ]
    fixed += [
        {"start": a, "end": b, "kind": "work", "title": "Work"} for a, b in shifts if b > now and a < day_end
    ]
    clashes = [c["title"] for c in timed if c["starts_at"] < sleep["wake"] and c["ends_at"] > sleep["bed"]]
    return {
        "now": now,
        "bed": sleep["bed"],
        "wake": sleep["wake"],
        "bed_passed": passed,
        "sleep_possible_hours": round((sleep["wake"] - max(now, sleep["bed"])) / HOUR, 1),
        "default_wake": sleep["default"],
        "night_shift": sleep["night"],
        "first_commitment": sleep["first"],
        "free_hours": round(hours["own"], 1),
        "work_hours": round(hours["work"], 1),
        "tasks": ranked,
        "blocks": sorted(blocks + fixed, key=lambda b: (b["start"], b["kind"] == "task")),
        "clashes": clashes,
    }
