import json
import re
from datetime import datetime

from fastapi.testclient import TestClient

from app.db import connect
from app.llm import LlmError
from app.planner import week

APP = {"X-Cognify": "1"}
NOTE = "Demo planning: the demo moves to Friday. I'll send the client summary."


class FakeModel:
    def __init__(self, **reply):
        self.reply = reply

    def embed(self, text):
        if self.reply.get("no_embeddings"):
            raise LlmError("quota")
        # Two directions of meaning: about a demo or presentation, or about something else.
        return [1.0, 0.0] if re.search("demo|presentation", text, re.I) else [0.0, 1.0]

    def generate_json(self, instructions, content, schema):
        if "Question:" in content:
            self.asked = content
            if self.reply.get("fail"):
                raise LlmError("quota")
            return json.dumps(self.reply)
        item = {
            "title": "Send the client summary",
            "owner": "Me",
            "source_quote": "I'll send",
            "owner_phrase": "I'll send",
            "due_date": "",
            "due_phrase": "",
            "category": "work",
            "group_name": "Demo",
        }
        return json.dumps({"title": "Demo planning", "summary": "s", "items": [item]})


def saved_note(app, client, google):
    google.sign_in(client)
    app.state.llm = FakeModel()
    added = client.post("/v1/notes", json={"text": NOTE, "written_on": "2026-12-22"}, headers=APP).json()
    note = client.get(f"/v1/notes/{added['id']}/reading").json()
    client.post(f"/v1/notes/{note['id']}/confirm", json={"items": note["items"]}, headers=APP)
    return note["id"]


def ask(client, text="When is the demo?"):
    return client.post("/v1/questions", json={"question": text}, headers=APP)


def test_original_note_is_shown_unchanged(app, client, google):
    note_id = saved_note(app, client, google)
    assert client.get(f"/v1/notes/{note_id}").json()["text"] == NOTE
    assert client.get("/v1/tasks").json()[0]["note_id"] == note_id


def test_delete_note_keeps_tasks_and_drops_the_source(app, client, google):
    note_id = saved_note(app, client, google)
    assert client.delete(f"/v1/notes/{note_id}", headers=APP).status_code == 204
    task = client.get("/v1/tasks").json()[0]
    assert (task["source"], task["note_id"], task["note_title"]) == ("note", None, None)
    app.state.llm = FakeModel(found=True, answer="Friday", note_ids=[note_id])
    assert not ask(client).json()["found"]  # a deleted note is never used
    assert client.get(f"/v1/notes/{note_id}").status_code == 404


def test_answer_names_its_note(app, client, google):
    note_id = saved_note(app, client, google)
    app.state.llm = FakeModel(found=True, answer="Friday.", note_ids=[note_id])
    result = ask(client).json()
    assert result["answer"] == "Friday." and result["sources"][0]["title"] == "Demo planning"


def test_answer_without_valid_source_is_not_found(app, client, google):
    saved_note(app, client, google)
    for ids in ([], [999]):
        app.state.llm = FakeModel(found=True, answer="Invented", note_ids=ids)
        assert ask(client).json() == {"found": False, "answer": "Not found in your notes.", "sources": []}
    assert not ask(client, 'zebra "OR" (').json()["found"]  # typed text is never search syntax
    app.state.llm = FakeModel(fail=True)
    assert ask(client).status_code == 502


def test_rename_moves_all_tasks(app, client, google):
    saved_note(app, client, google)
    client.post("/v1/tasks", json={"title": "x", "category": "work", "group_name": "Demo"}, headers=APP)
    moved = client.post("/v1/tasks/rename-group", json={"old": "Demo", "new": "Client demo"}, headers=APP)
    assert moved.json() == {"moved": 2}
    assert {t["group_name"] for t in client.get("/v1/tasks").json()} == {"Client demo"}


def test_another_users_notes_are_unreachable(app, client, google):
    note_id = saved_note(app, client, google)
    bob = TestClient(app, follow_redirects=False)
    google.who = "bob"
    google.sign_in(bob)
    assert bob.get("/v1/notes").json() == []
    assert bob.get(f"/v1/notes/{note_id}").status_code == 404
    assert bob.delete(f"/v1/notes/{note_id}", headers=APP).status_code == 404
    app.state.llm = FakeModel(found=True, answer="Friday", note_ids=[note_id])
    assert not ask(bob).json()["found"]
    rename = {"old": "Demo", "new": "Mine"}
    assert bob.post("/v1/tasks/rename-group", json=rename, headers=APP).status_code == 404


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


def test_week_offset_is_limited(client, google):
    google.sign_in(client)
    assert client.get("/v1/plan/week?offset=9").status_code == 422
    assert client.get("/v1/plan/week?offset=-53").status_code == 422


def test_a_question_in_other_words_finds_the_note(app, client, google, settings):
    note_id = saved_note(app, client, google)
    for model in (
        FakeModel(found=True, answer="Friday.", note_ids=[note_id]),
        FakeModel(found=True, answer="Friday.", note_ids=[note_id], no_embeddings=True),
    ):
        app.state.llm = model
        found = ask(client, "When is the presentation?").json()["found"]
        # No word is shared, so without embeddings there is nothing to find.
        assert found is not model.reply.get("no_embeddings", False)
    with connect(settings.database_path) as db:
        db.execute("UPDATE notes SET embedding = NULL")  # a note saved before this feature
    app.state.llm = FakeModel(found=True, answer="Friday.", note_ids=[note_id])
    assert ask(client, "When is the presentation?").json()["found"]
    with connect(settings.database_path) as db:
        assert db.execute("SELECT embedding FROM notes").fetchone()[0]


def test_questions_still_work_by_words_without_embeddings(app, client, google):
    note_id = saved_note(app, client, google)
    app.state.llm = FakeModel(found=True, answer="Friday.", note_ids=[note_id], no_embeddings=True)
    assert ask(client, "When is the demo?").json()["found"]
