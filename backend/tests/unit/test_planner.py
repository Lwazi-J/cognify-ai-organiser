"""The daily plan: ranking, bedtime and placing."""

from datetime import datetime

from app.planner import plan

MONDAY_EVENING = datetime(2027, 1, 11, 18, 0)


def profile(kind="student", **changes):
    return {
        "kind": kind,
        "work_days": [0, 1, 2, 3, 4],
        "work_start": "08:00",
        "work_end": "16:30",
        "sleep_hours": 8,
        "ready_hours": 1,
        "travel_hours": 1,
        **changes,
    }


def task(id, due=None, priority="medium", category="study", hours=None, group=None):
    return {
        "id": id,
        "title": f"task {id}",
        "status": "open",
        "is_mine": True,
        "category": category,
        "due_at": due,
        "priority": priority,
        "estimate_hours": hours,
        "group_name": group,
        "created_at": "2027-01-01",
    }


def event(start, end, title="class", kind="class", group=None):
    return {
        "title": title,
        "kind": kind,
        "group_name": group,
        "all_day": 0,
        "starts_at": start,
        "ends_at": end,
    }


def ids(result):
    return [t["id"] for t in result["tasks"]]


def test_overdue_ranks_first():
    result = plan(
        [task(1, "2027-01-11"), task(2, "2027-01-10"), task(3), task(4, "2027-01-12")],
        [],
        profile(),
        MONDAY_EVENING,
    )
    assert ids(result) == [2, 1, 4, 3]
    assert result["tasks"][0]["reason"] == "Overdue by 1 day"


def test_order_is_stable():
    tasks = [task(3, "2027-01-20"), task(1, "2027-01-20"), task(2, "2027-01-20", "high")]
    assert (
        ids(plan(tasks, [], profile(), MONDAY_EVENING))
        == ids(plan(tasks[::-1], [], profile(), MONDAY_EVENING))
        == [2, 1, 3]
    )


def test_exam_in_same_group_moves_task_up():
    exam = event(datetime(2027, 1, 15, 9), datetime(2027, 1, 15, 11), "Exam", "exam", "Databases")
    result = plan([task(1, "2027-01-18"), task(2, group="databases")], [exam], profile(), MONDAY_EVENING)
    assert ids(result) == [2, 1] and result["tasks"][0]["reason"] == "Exam on Friday"


def test_0800_class_gives_2300():
    lecture = event(datetime(2027, 1, 12, 8), datetime(2027, 1, 12, 9))
    result = plan([], [lecture], profile(), MONDAY_EVENING)
    assert result["bed"] == datetime(2027, 1, 11, 23) and not result["default_wake"]


def test_late_first_commitment_keeps_2300():
    lecture = event(datetime(2027, 1, 12, 14), datetime(2027, 1, 12, 15))
    assert plan([], [lecture], profile(), MONDAY_EVENING)["bed"] == datetime(2027, 1, 11, 23)


def test_sleep_target_moves_bedtime():
    result = plan([], [], profile(sleep_hours=9), MONDAY_EVENING)
    assert result["bed"] == datetime(2027, 1, 11, 22) and result["default_wake"]


def test_night_shift_sleeps_on_arrival_home():
    night = profile("employee", work_start="22:00", work_end="06:00")
    result = plan(
        [],
        [event(datetime(2027, 1, 12, 9), datetime(2027, 1, 12, 10), "Bank")],
        night,
        datetime(2027, 1, 12, 6, 30),
    )
    assert (result["bed"], result["wake"]) == (datetime(2027, 1, 12, 7), datetime(2027, 1, 12, 15))
    assert result["night_shift"] and result["clashes"] == ["Bank"]


def test_night_shift_work_is_planned_during_the_shift():
    night = profile("employee", work_start="22:00", work_end="06:00")
    result = plan([task(1, category="work")], [], night, datetime(2027, 1, 12, 15, 30))
    assert result["blocks"][-1]["start"] == datetime(2027, 1, 12, 22)
    assert result["free_hours"] == 5.5  # 15:30 until an hour before the shift


def test_study_tasks_avoid_working_hours():
    result = plan([task(1), task(2, category="work")], [], profile("both"), datetime(2027, 1, 11, 9))
    start = {b["task_id"]: b["start"] for b in result["blocks"] if b["kind"] == "task"}
    assert start == {1: datetime(2027, 1, 11, 16, 30), 2: datetime(2027, 1, 11, 9)}


def test_work_task_after_hours_waits_for_work_time():
    result = plan([task(1, category="work")], [], profile("both"), MONDAY_EVENING)
    assert result["tasks"][0]["waits_for_work"] and not result["tasks"][0]["fits"]


def test_unplaced_tasks_are_listed_and_bedtime_holds():
    result = plan(
        [task(1, "2027-01-11", hours=4), task(2, "2027-01-11", hours=2)], [], profile(), MONDAY_EVENING
    )
    # Two breaks use 20 minutes of the evening, so the second task is shorter for it.
    assert [(t["fits"], t["hours_left_over"]) for t in result["tasks"]] == [(True, 0), (False, 1.5)]
    assert max(b["end"] for b in result["blocks"]) <= result["bed"]


def test_bedtime_passed():
    result = plan([task(1)], [], profile(), datetime(2027, 1, 11, 23, 30))
    assert result["bed_passed"] and result["sleep_possible_hours"] == 7.5
    assert not result["tasks"][0]["fits"]


def test_done_and_other_peoples_tasks_are_left_out():
    done, theirs = {**task(1), "status": "done"}, {**task(2), "is_mine": False}
    assert plan([done, theirs], [], profile(), MONDAY_EVENING)["tasks"] == []


def task_times(result):
    return [
        (b["task_id"], f"{b['start']:%H:%M}", f"{b['end']:%H:%M}")
        for b in result["blocks"]
        if b["kind"] == "task"
    ]


def test_a_break_follows_90_minutes_on_one_task():
    result = plan([task(1, hours=3)], [], profile(), MONDAY_EVENING)
    assert task_times(result) == [(1, "18:00", "19:30"), (1, "19:40", "21:10")]


def test_the_90_minutes_run_across_tasks():
    result = plan([task(1, hours=1), task(2, hours=1)], [], profile(), MONDAY_EVENING)
    assert task_times(result) == [(1, "18:00", "19:00"), (2, "19:00", "19:30"), (2, "19:40", "20:10")]
