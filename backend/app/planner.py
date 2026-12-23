"""Planning rules (LLD section 3.3). No database, network or clock: everything is passed in.

All datetimes are the user's local time without a time zone.
"""

from datetime import date, datetime, time, timedelta

DEFAULT_WAKE = time(7, 0)
PRIORITY = {"high": 0, "medium": 1, "low": 2}
HOUR = timedelta(hours=1)
# After this long on tasks without a gap, a break.
STRETCH = timedelta(minutes=90)
BREAK = timedelta(minutes=10)


def _at(day: date, clock: str) -> datetime:
    return datetime.combine(day, time.fromisoformat(clock))


def _shifts(profile: dict, today: date, ahead: int = 3, back: int = 2) -> list[tuple[datetime, datetime]]:
    """Working hours from `back` days ago to `ahead` days on. A shift may cross midnight."""
    if profile["kind"] == "student":
        return []
    shifts = []
    for offset in range(-back, ahead + 1):
        day = today + timedelta(days=offset)
        if day.weekday() not in profile["work_days"]:
            continue
        start, end = _at(day, profile["work_start"]), _at(day, profile["work_end"])
        if end <= start:
            end += timedelta(days=1)
        shifts.append((start, end))
    return shifts


def _sleeps(profile: dict, commitments: list, shifts: list, today: date, ahead: int = 3) -> list[dict]:
    """One sleep for each morning (or day after a night shift) around today."""
    starts = [(c["starts_at"], c["title"]) for c in commitments if not c["all_day"]]
    starts += [(start, "work") for start, _ in shifts]
    sleeps = []
    for offset in range(-1, ahead + 1):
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


def _hours(intervals: list) -> float:
    return sum((b - a) / HOUR for a, b in intervals)


def _free(windows: list, profile: dict, shifts: list, timed: list) -> dict:
    """Waking windows less commitments, split into time for own tasks and time at work."""
    busy = [(c["starts_at"], c["ends_at"]) for c in timed]
    if profile["kind"] == "student":
        return {"own": _subtract(windows, busy), "work": []}
    blocked = list(busy)
    for start, finish in shifts:
        night = start.date() < finish.date()
        after = profile["travel_hours"] * HOUR if night else timedelta()
        blocked.append((start - profile["ready_hours"] * HOUR, finish + after))
    at_work = [(max(a, c), min(b, d)) for a, b in windows for c, d in shifts if max(a, c) < min(b, d)]
    return {"own": _subtract(windows, blocked), "work": _subtract(at_work, busy)}


def _fill(order: list, free: dict, profile: dict) -> tuple[list, dict, dict]:
    """Give each task, in the order given, the earliest free time before it is due.

    Returns the task blocks, the hours each task is short, and the free time left.
    """
    free, blocks, short = dict(free), [], {}
    worked = {}  # the end of a block -> the unbroken time on tasks up to it
    for task in order:
        pool = "work" if profile["kind"] != "student" and task["category"] == "work" else "own"
        needed = (task["estimate_hours"] or 1) * HOUR
        deadline = None
        if task["due_at"] and task["band"] != 0:
            deadline = datetime.combine(date.fromisoformat(task["due_at"][:10]), time()) + timedelta(days=1)
        taken = []  # this task's blocks and the breaks before them
        for start, finish in free[pool]:
            if deadline:
                finish = min(finish, deadline)
            while needed and start < finish:
                run = worked.get(start, timedelta())
                if run >= STRETCH:
                    end = min(start + BREAK, finish)
                    taken.append((start, end))
                    start = end
                    continue
                end = start + min(needed, finish - start, STRETCH - run)
                worked[end] = run + (end - start)
                needed -= end - start
                taken.append((start, end))
                blocks.append(
                    {
                        "start": start,
                        "end": end,
                        "kind": "task",
                        "title": task["title"],
                        "category": task["category"],
                        "task_id": task["id"],
                    }
                )
                start = end
            if not needed:
                break
        free[pool] = _subtract(free[pool], taken)
        short[task["id"]] = needed
    return blocks, short, free


def _place(ranked: list, free: dict, profile: dict) -> list:
    """Place the tasks in rank order; if a due task does not fit, try due-date order as well.

    The second try is used only when it fits another due task and drops none that fitted.
    Marks each task with whether it fitted, and uses up `free`. `ranked` keeps its order.
    """
    had_work_time = bool(free["work"])
    blocks, short, left = _fill(ranked, free, profile)
    due = {t["id"] for t in ranked if t["due_at"] and t["band"] != 0}
    fitted = {i for i in due if not short[i]}
    if fitted != due:
        by_date = sorted(ranked, key=lambda t: (t["due_at"] is None, t["due_at"] or ""))
        again = _fill(by_date, free, profile)
        if {i for i in due if not again[1][i]} > fitted:
            blocks, short, left = again
    free.update(left)
    for task in ranked:
        needed = short[task["id"]]
        in_work = profile["kind"] != "student" and task["category"] == "work"
        task["fits"] = not needed
        task["hours_left_over"] = round(needed / HOUR, 2)
        task["waits_for_work"] = bool(needed) and in_work and not had_work_time
    return blocks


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
    free = _free(window, profile, shifts, timed)
    hours = {name: _hours(slots) for name, slots in free.items()}
    ranked = rank(tasks, now, commitments)
    blocks = _place(ranked, free, profile)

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


def week(tasks: list, commitments: list, profile: dict, now: datetime, offset: int = 0) -> dict:
    """Monday to Sunday, `offset` weeks from this one.

    Tasks are placed from now to the end of the shown week, so one placed in an earlier
    week is not placed again. Days already gone show bookings and finished tasks.
    """
    today = now.date()
    monday = today - timedelta(days=today.weekday()) + timedelta(weeks=offset)
    sunday = monday + timedelta(days=6)
    ahead = (sunday - today).days + 2
    shifts = _shifts(profile, today, ahead, back=max(2, (today - monday).days + 1))
    timed = [c for c in commitments if not c["all_day"]]
    sleeps, windows = [], []
    if offset >= 0:
        sleeps = _sleeps(profile, commitments, shifts, today, ahead)
        # A waking window runs from one sleep to the next and belongs to the day it starts on.
        for before, after in zip(sleeps, sleeps[1:], strict=False):
            start, end = max(now, before["wake"]), after["bed"]
            if start < end and before["wake"].date() <= sunday:
                windows.append((start, end))
    free = _free(windows, profile, shifts, timed)
    ranked = rank(tasks, now, commitments) if offset >= 0 else []
    blocks = _place(ranked, free, profile)

    days = []
    for offset in range(7):
        day = monday + timedelta(days=offset)
        fixed = [
            {"start": c["starts_at"], "end": c["ends_at"], "kind": c["kind"], "title": c["title"]}
            for c in timed
            if c["starts_at"].date() == day
        ]
        fixed += [
            {"start": a, "end": b, "kind": "work", "title": "Work"} for a, b in shifts if a.date() == day
        ]
        # Times after midnight belong to the waking day that began before them.
        own = [b for b in blocks if _waking_day(b["start"], windows) == day]
        days.append(
            {
                "date": day,
                "past": day < today,
                "done": [
                    t["title"]
                    for t in tasks
                    if t["status"] == "done" and t["is_mine"] and t.get("done_on") == day
                ],
                "all_day": [
                    c["title"]
                    for c in commitments
                    if c["all_day"] and c["starts_at"].date() <= day < c["ends_at"].date()
                ],
                "blocks": sorted(fixed + own, key=lambda b: (b["start"], b["kind"] == "task")),
                "free_hours": round(_hours([w for w in free["own"] if _waking_day(w[0], windows) == day]), 1),
                "bed": next((s["bed"] for s in sleeps if s["bed"] > datetime.combine(day, time(12))), None),
            }
        )
    # This week also lists what is already overdue; a later week only what is due in it.
    first_due = monday.isoformat() if offset > 0 else ""
    by_sunday = sunday.isoformat()
    unplaced = [
        task
        for task in ranked
        if not task["fits"] and task["due_at"] and first_due <= task["due_at"][:10] <= by_sunday
    ]
    return {"days": days, "unplaced": unplaced}


def _waking_day(moment: datetime, windows: list) -> date:
    return next((a.date() for a, b in windows if a <= moment < b), moment.date())
