import json
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from app.db.database import connect, init_db
from app.services import calendar

APP = {"X-Cognify": "1"}
DAY = date.today() + timedelta(days=3)
STAMP = DAY.strftime("%Y%m%d")


def ics(*events):
    body = "".join(
        f"BEGIN:VEVENT\r\nUID:{title}\r\nSUMMARY:{title}\r\nDTSTART:{STAMP}T{start}00Z\r\n"
        f"DTEND:{STAMP}T{end}00Z\r\n{extra}END:VEVENT\r\n"
        for title, start, end, extra in events
    )
    return f"BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:test\r\n{body}END:VCALENDAR\r\n".encode()


class FakeModel:
    def __init__(self):
        self.entries, self.content = [], None

    def generate_json(self, instructions, content, schema):
        self.content = content
        return json.dumps({"entries": self.entries})


def entry(title, **values):
    return {"title": title, "date": "", "weekday": "", "start": "", "end": "", "group_name": "", **values}


@pytest.fixture
def alice(app, client, google):
    google.sign_in(client)
    app.state.llm = FakeModel()
    return client


@pytest.fixture
def events(monkeypatch):
    """Stand-in for Google Calendar: change the returned list to change the calendar."""
    found = [
        {
            "summary": "Team meeting",
            "start": {"dateTime": f"{DAY}T09:00:00+00:00"},
            "end": {"dateTime": f"{DAY}T10:00:00+00:00"},
        },
        {"summary": "Holiday", "start": {"date": str(DAY)}, "end": {"date": str(DAY + timedelta(days=1))}},
        {"status": "cancelled", "summary": "Gone"},
    ]
    monkeypatch.setattr(calendar, "access_token", lambda settings, refresh: "token")
    monkeypatch.setattr(calendar, "list_events", lambda *args: list(found))
    return found


def upload(client, data):
    return client.post("/v1/imports/calendar", files={"file": ("a.ics", data)}, headers=APP)


def confirm(client, import_id, **body):
    return client.post(f"/v1/imports/{import_id}/confirm", json=body, headers=APP)


def titles(client):
    return [e["title"] for e in client.get("/v1/calendar").json()["upcoming"]]


def test_reimport_adds_nothing(alice):
    data = ics(("Dentist", "0900", "1000", ""))
    first = upload(alice, data).json()
    assert titles(alice) == []  # nothing is saved before confirming
    assert confirm(alice, first["id"], keep=[0]).json() == {"added": 1, "tasks": 0}
    assert confirm(alice, first["id"], keep=[0]).status_code == 409
    assert confirm(alice, upload(alice, data).json()["id"], keep=[0]).json()["added"] == 0
    assert titles(alice) == ["Dentist"]


def test_repeating_event_appears_on_each_date(alice):
    preview = upload(alice, ics(("Gym", "0600", "0700", "RRULE:FREQ=DAILY;COUNT=3\r\n"))).json()
    assert len({e["starts_at"] for e in preview["entries"]}) == 3


def test_bad_and_large_files_are_refused(alice):
    assert upload(alice, b"not a calendar").status_code == 400
    assert upload(alice, b"x" * (5 * 1024 * 1024 + 1)).status_code == 413


def test_refresh_is_idempotent_and_removes_deleted(alice, events):
    for _ in range(2):
        assert alice.post("/v1/calendar/refresh", headers=APP).status_code == 200
    assert sorted(titles(alice)) == ["Holiday", "Team meeting"]
    del events[0]
    alice.post("/v1/calendar/refresh", headers=APP)
    assert titles(alice) == ["Holiday"]


def test_refresh_keeps_file_events_and_shared_event_appears_once(alice, events):
    preview = upload(alice, ics(("Dentist", "1100", "1200", ""), ("Team meeting", "0900", "1000", ""))).json()
    confirm(alice, preview["id"], keep=[0, 1])
    alice.post("/v1/calendar/refresh", headers=APP)
    assert sorted(titles(alice)) == ["Dentist", "Holiday", "Team meeting"]


def test_revoked_permission_keeps_events_and_asks_to_reconnect(alice, events, monkeypatch):
    alice.post("/v1/calendar/refresh", headers=APP)

    def revoked(settings, refresh):
        raise calendar.Revoked

    monkeypatch.setattr(calendar, "access_token", revoked)
    assert alice.post("/v1/calendar/refresh", headers=APP).status_code == 403
    state = alice.get("/v1/calendar").json()
    assert not state["connected"] and len(state["upcoming"]) == 2


def test_declined_calendar_cannot_refresh(client, google):
    google.scope = "openid email profile"
    google.sign_in(client)
    assert client.post("/v1/calendar/refresh", headers=APP).status_code == 403


def test_entry_without_date_is_rejected(app, alice):
    app.state.llm.entries = [entry("Networks exam", start="09:00", end="11:00", date="soon")]
    preview = alice.post("/v1/imports/timetable", data={"kind": "exam", "text": "x"}, headers=APP).json()
    assert preview["entries"][0]["date"] == ""
    assert confirm(alice, preview["id"], entries=preview["entries"]).status_code == 422
    assert titles(alice) == [] and alice.get("/v1/tasks").json() == []


def test_exam_creates_task_and_overlaps_are_reported(app, alice):
    exam = entry("Databases exam", date=str(DAY), start="09:00", end="11:00", group_name="Databases")
    app.state.llm.entries = [exam, {**exam, "title": "Networks exam", "start": "10:00"}]
    preview = alice.post("/v1/imports/timetable", data={"kind": "exam", "text": "x"}, headers=APP).json()
    assert confirm(alice, preview["id"], entries=preview["entries"]).json() == {"added": 2, "tasks": 2}
    task = alice.get("/v1/tasks").json()[0]
    assert (task["source"], task["due_at"], task["category"]) == ("exam", str(DAY), "study")
    assert alice.get("/v1/calendar").json()["clashes"][0].startswith("Databases exam and Networks exam")


def test_photo_is_sent_to_the_model_and_classes_repeat(app, alice):
    app.state.llm.entries = [entry("Databases class", weekday="Tuesday", start="18:00", end="19:00")]
    photo = {"file": ("t.png", b"\x89PNG....")}
    preview = alice.post("/v1/imports/timetable", data={"kind": "class"}, files=photo, headers=APP).json()
    assert app.state.llm.content[1]["type"] == "image"
    assert confirm(alice, preview["id"], entries=preview["entries"]).status_code == 422
    until = str(date.today() + timedelta(days=20))
    assert confirm(alice, preview["id"], entries=preview["entries"], repeat_until=until).json()["added"] == 3


def test_another_users_import_is_not_found(app, alice, google):
    preview = upload(alice, ics(("Dentist", "0900", "1000", ""))).json()
    bob = TestClient(app, follow_redirects=False)
    google.who = "bob"
    google.sign_in(bob)
    assert confirm(bob, preview["id"], keep=[0]).status_code == 404


def saved(client):
    return client.get("/v1/calendar").json()["imports"]


def remove(client, import_id):
    return client.delete(f"/v1/imports/{import_id}", headers=APP)


def test_removing_an_import_takes_only_what_it_added(app, alice, events):
    alice.post("/v1/calendar/refresh", headers=APP)
    dentist = upload(alice, ics(("Dentist", "1100", "1200", ""))).json()
    confirm(alice, dentist["id"], keep=[0])
    app.state.llm.entries = [entry("Databases exam", date=str(DAY), start="13:00", end="15:00")]
    exams = alice.post("/v1/imports/timetable", data={"kind": "exam", "text": "x"}, headers=APP).json()
    confirm(alice, exams["id"], entries=exams["entries"])
    alice.post("/v1/tasks", json={"title": "Buy milk", "category": "study"}, headers=APP)

    assert [item["id"] for item in saved(alice)] == [exams["id"], dentist["id"]]
    assert remove(alice, exams["id"]).status_code == 204
    assert sorted(titles(alice)) == ["Dentist", "Holiday", "Team meeting"]
    assert [t["title"] for t in alice.get("/v1/tasks").json()] == ["Buy milk"]
    assert [item["id"] for item in saved(alice)] == [dentist["id"]]
    assert remove(alice, exams["id"]).status_code == 404


def test_another_user_cannot_remove_an_import(app, alice, google):
    preview = upload(alice, ics(("Dentist", "0900", "1000", ""))).json()
    confirm(alice, preview["id"], keep=[0])
    bob = TestClient(app, follow_redirects=False)
    google.who = "bob"
    google.sign_in(bob)
    assert remove(bob, preview["id"]).status_code == 404
    assert saved(bob) == [] and titles(alice) == ["Dentist"]


def test_an_older_database_gains_the_new_columns(tmp_path):
    path = str(tmp_path / "old.db")
    init_db(path)
    with connect(path) as db:
        for table in ("commitments", "tasks"):
            db.execute(f"ALTER TABLE {table} DROP COLUMN import_id")
    init_db(path)
    init_db(path)
    with connect(path) as db:
        for table in ("commitments", "tasks"):
            assert "import_id" in [row["name"] for row in db.execute(f"PRAGMA table_info({table})")]


def test_refresh_keeps_events_older_than_it_reads(alice, events, settings):
    def meeting(title, days_ago):
        day = date.today() - timedelta(days=days_ago)
        return {
            "summary": title,
            "start": {"dateTime": f"{day}T09:00:00+00:00"},
            "end": {"dateTime": f"{day}T10:00:00+00:00"},
        }

    events[:] = [meeting("Long ago", 90), meeting("Last month", 30)]
    alice.post("/v1/calendar/refresh", headers=APP)
    events[:] = []  # Google no longer returns either
    alice.post("/v1/calendar/refresh", headers=APP)
    with connect(settings.database_path) as db:
        assert [r["title"] for r in db.execute("SELECT title FROM commitments")] == ["Long ago"]


def test_entries_from_before_imports_were_recorded_can_be_removed(app, alice, events, settings):
    alice.post("/v1/calendar/refresh", headers=APP)
    app.state.llm.entries = [entry("Maths exam", date=str(DAY), start="09:00", end="11:00")]
    preview = alice.post("/v1/imports/timetable", data={"kind": "exam", "text": "x"}, headers=APP).json()
    confirm(alice, preview["id"], entries=preview["entries"])
    with connect(settings.database_path) as db:  # as saved by an earlier version
        db.execute("UPDATE commitments SET import_id = NULL")
        db.execute("UPDATE tasks SET import_id = NULL")
    alice.post("/v1/tasks", json={"title": "Mine", "category": "study"}, headers=APP)
    preview = upload(alice, ics(("Dentist", "1400", "1500", ""))).json()
    confirm(alice, preview["id"], keep=[0])

    found = saved(alice)
    assert [(i["type"], i["count"]) for i in found] == [("calendar", 1), ("earlier", 1)]
    assert remove(alice, found[1]["id"]).status_code == 204
    assert [i["type"] for i in saved(alice)] == ["calendar"]
    assert sorted(titles(alice)) == ["Dentist", "Holiday", "Team meeting"]
    assert [t["title"] for t in alice.get("/v1/tasks").json()] == ["Mine"]


def test_earlier_entries_are_each_users_own(app, alice, google, settings):
    preview = upload(alice, ics(("Dentist", "1400", "1500", ""))).json()
    confirm(alice, preview["id"], keep=[0])
    with connect(settings.database_path) as db:
        db.execute("UPDATE commitments SET import_id = NULL")
    bob = TestClient(app, follow_redirects=False)
    google.who = "bob"
    google.sign_in(bob)
    assert saved(bob) == [] and remove(bob, 0).status_code == 204
    assert titles(alice) == ["Dentist"]


def test_a_view_reads_the_entries_of_its_days_past_ones_included(app, alice, settings):
    def add(title, starts, ends, kind="event", all_day=0):
        with connect(settings.database_path) as db:
            db.execute(
                "INSERT INTO commitments (user_id, title, starts_at, ends_at, all_day, kind, source)"
                " VALUES (1, ?, ?, ?, ?, ?, 'file')",
                (title, starts, ends, all_day, kind),
            )

    add("Old class", "2020-03-02T09:00:00+00:00", "2020-03-02T10:00:00+00:00", "class")
    add("Trip", "2020-02-28T00:00:00", "2020-03-03T00:00:00", all_day=1)
    add("Ends as March starts", "2020-02-29T00:00:00", "2020-03-01T00:00:00", all_day=1)
    add("April", "2020-04-10T09:00:00+00:00", "2020-04-10T10:00:00+00:00")

    def read(first, last):
        return alice.get(f"/v1/calendar/entries?from={first}&to={last}")

    found = read("2020-03-01", "2020-03-31").json()
    assert [(e["title"], e["kind"]) for e in found] == [("Trip", "event"), ("Old class", "class")]
    assert read("2020-03-31", "2020-03-01").status_code == 422
    assert read("2020-01-01", "2020-12-31").status_code == 422


def test_each_person_reads_only_their_own_entries_and_next_dates(app, alice, google):
    app.state.llm.entries = [entry("Databases exam", date=str(DAY), start="13:00", end="15:00")]
    preview = alice.post("/v1/imports/timetable", data={"kind": "exam", "text": "x"}, headers=APP).json()
    confirm(alice, preview["id"], entries=preview["entries"])
    address = f"/v1/calendar/entries?from={DAY}&to={DAY}"
    assert [e["title"] for e in alice.get(address).json()] == ["Databases exam"]
    assert alice.get("/v1/calendar").json()["next"] == {"class": None, "exam": str(DAY)}
    bob = TestClient(app, follow_redirects=False)
    google.who = "bob"
    google.sign_in(bob)
    assert bob.get(address).json() == []
    assert bob.get("/v1/calendar").json()["next"] == {"class": None, "exam": None}
