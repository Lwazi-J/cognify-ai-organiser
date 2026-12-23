"""The week plan."""

from datetime import datetime

from app.planner import week

PROFILE = {
    "kind": "both",
    "work_days": [0, 1, 2, 3, 4],
    "work_start": "08:00",
    "work_end": "16:30",
    "sleep_hours": 8,
    "ready_hours": 1,
    "travel_hours": 1,
}


TUESDAY = datetime(2027, 1, 12, 18, 0)


def task(id, due, hours=1, category="study"):
    return {
        "id": id,
        "title": f"task {id}",
        "status": "open",
        "is_mine": True,
        "category": category,
        "due_at": due,
        "priority": "medium",
        "estimate_hours": hours,
        "group_name": None,
        "created_at": "2027-01-01",
    }


def test_week_places_tasks_before_due_dates_and_within_waking_hours():
    lecture = {
        "title": "Lecture",
        "kind": "class",
        "group_name": None,
        "all_day": 0,
        "starts_at": datetime(2027, 1, 12, 19),
        "ends_at": datetime(2027, 1, 12, 20),
    }
    result = week([task(1, "2027-01-13", 6), task(2, "2027-01-15", 1, "work")], [lecture], PROFILE, TUESDAY)
    days = {d["date"].day: d for d in result["days"]}
    assert days[11]["past"] and not [b for b in days[11]["blocks"] if b["kind"] == "task"]
    blocks = [b for d in result["days"] for b in d["blocks"] if b["kind"] == "task"]
    assert all(b["start"] >= TUESDAY for b in blocks)
    assert all(
        b["end"] <= datetime(2027, 1, 12, 19) or b["start"] >= datetime(2027, 1, 12, 20) for b in blocks
    )
    assert all(b["end"] <= datetime(2027, 1, 14) for b in blocks if b["task_id"] == 1)
    assert [b["start"] for b in blocks if b["task_id"] == 2] == [datetime(2027, 1, 13, 8)]
    assert result["unplaced"] == []


def test_unplaced_tasks_are_listed():
    result = week([task(1, "2027-01-12", 9), task(2, "2027-02-01", 200)], [], PROFILE, TUESDAY)
    assert [t["id"] for t in result["unplaced"]] == [1]  # only what is due this week


def test_next_week_carries_on_from_this_one():
    tasks = [task(1, "2027-01-22", 80)]
    now_week, later = (week(tasks, [], PROFILE, TUESDAY, offset) for offset in (0, 1))
    assert [d["date"].day for d in later["days"]] == list(range(18, 25))
    placed = [b for w in (now_week, later) for d in w["days"] for b in d["blocks"] if b["kind"] == "task"]
    hours = sum((b["end"] - b["start"]).total_seconds() / 3600 for b in placed)
    assert any(b["start"].day >= 18 for b in placed)
    assert hours <= 80  # nothing is placed in both weeks
    assert len({b["start"] for b in placed}) == len(placed)


def test_a_past_week_shows_bookings_only():
    earlier = week([task(1, "2027-01-13", 1)], [], PROFILE, TUESDAY, -1)
    assert [d["date"].day for d in earlier["days"]] == list(range(4, 11))
    assert all(d["past"] and d["bed"] is None for d in earlier["days"])
    kinds = [b["kind"] for d in earlier["days"] for b in d["blocks"]]
    assert kinds and set(kinds) == {"work"} and earlier["unplaced"] == []


def test_a_due_task_is_rescued_without_changing_the_ranking():
    # By rank the high-priority task goes first and leaves too little before Friday for the other.
    tasks = [{**task(1, "2027-01-17", 40), "priority": "high"}, task(2, "2027-01-15", 20)]
    result = week(tasks, [], {**PROFILE, "kind": "student"}, TUESDAY)
    assert result["unplaced"] == []
    first = next(b for d in result["days"] for b in d["blocks"] if b["kind"] == "task")
    assert first["task_id"] == 2


def test_rank_order_stands_when_trying_again_would_not_help():
    tasks = [{**task(1, "2027-01-13", 15), "priority": "high"}, task(2, "2027-01-13", 15)]
    result = week(tasks, [], {**PROFILE, "kind": "student"}, TUESDAY)
    assert [t["id"] for t in result["unplaced"]] == [2]
