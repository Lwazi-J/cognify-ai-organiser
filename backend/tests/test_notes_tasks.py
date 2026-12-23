import json

import pytest
from fastapi.testclient import TestClient

from app.db import connect
from app.llm import LlmError
from app.main import create_app
from app.models import Extraction
from app.services.notes import check_items

APP = {"X-Cognify": "1"}
NOTE = "Stand-up: I'll send the client summary by Friday. Lerato will book the room. Slides need updating."


def item(title, owner="", owner_phrase="", due_date="", due_phrase="", source_quote=""):
    return {
        "title": title,
        "source_quote": source_quote,
        "owner": owner,
        "owner_phrase": owner_phrase,
        "due_date": due_date,
        "due_phrase": due_phrase,
        "category": "work",
        "group_name": "",
    }


REPLY = {
    "title": "Stand-up",
    "summary": "Actions from the stand-up.",
    "items": [
        item("Send the client summary", "Me", "I'll send", "2026-12-25", "by Friday"),
        item("Book the room", "Lerato", "Lerato will book"),
        # Neither the owner nor the date below is in the note.
        item("Update the slides", "Sipho", "Sipho will update", "2026-12-30", "next Wednesday"),
    ],
}


class FakeModel:
    def __init__(self):
        self.replies = [json.dumps(REPLY)]

    def embed(self, text):
        return [1.0, 0.0]

    def generate_json(self, instructions, content, schema):
        reply = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
        if isinstance(reply, Exception):
            raise reply
        return reply


@pytest.fixture
def model(app):
    app.state.llm = FakeModel()
    return app.state.llm


@pytest.fixture
def alice(client, google):
    google.sign_in(client)
    return client


def add_note(client, text=NOTE):
    return client.post("/v1/notes", json={"text": text, "written_on": "2026-12-22"}, headers=APP)


def reading(client, note_id):
    return client.get(f"/v1/notes/{note_id}/reading").json()


def read_note(client, text=NOTE):
    """Add a note and return what the screen then asks for. Tests run the reading at once."""
    return reading(client, add_note(client, text).json()["id"])


def confirm(client, note_id, items):
    return client.post(f"/v1/notes/{note_id}/confirm", json={"items": items}, headers=APP)


def keep(entry):
    return {k: v for k, v in entry.items()}


def test_unsupported_date_and_owner_are_cleared(alice, model):
    items = read_note(alice)["items"]
    assert (items[0]["owner"], items[0]["due_at"], items[0]["due_phrase"]) == (
        "Me",
        "2026-12-25",
        "by Friday",
    )
    assert (items[1]["owner"], items[1]["is_mine"], items[1]["due_at"]) == ("Lerato", False, None)
    assert (items[2]["owner"], items[2]["due_at"], items[2]["due_phrase"]) == (None, None, None)


def test_speaker_label_names_the_owner():
    note = "[00:01] Priya: the contract expires, I'll review it.\nMe: I can do the onboarding doc."
    reply = Extraction.model_validate(
        {
            "title": "t",
            "summary": "s",
            "items": [
                item("Review the contract", "Priya", "I'll review it"),
                item("Claimed as mine", "Me", "I'll review it"),
                item("Ambiguous", "Priya", "I"),
                item("Onboarding doc", "Me", "I can do"),
            ],
        }
    )
    owners = [(i["owner"], i["is_mine"]) for i in check_items(reply, note, "Demo User")]
    assert owners == [("Priya", False), (None, True), (None, True), ("Me", True)]


def test_only_confirmed_items_become_tasks(alice, model):
    note = read_note(alice)
    assert alice.get("/v1/tasks").json() == []
    saved = confirm(alice, note["id"], [keep(note["items"][0])])
    assert saved.status_code == 201
    tasks = alice.get("/v1/tasks").json()
    assert [t["title"] for t in tasks] == ["Send the client summary"]
    assert (tasks[0]["source"], tasks[0]["note_title"]) == ("note", "Stand-up")


def test_confirming_twice_saves_once(alice, model):
    note = read_note(alice)
    confirm(alice, note["id"], [keep(note["items"][0])])
    assert confirm(alice, note["id"], [keep(note["items"][0])]).status_code == 409
    assert len(alice.get("/v1/tasks").json()) == 1


def test_failed_extraction_keeps_note_and_can_retry(alice, model):
    model.replies = [LlmError("quota"), json.dumps(REPLY)]
    failed = read_note(alice)
    assert failed["status"] == "failed" and failed["text"] == NOTE and "try again" in failed["error"]
    assert alice.post(f"/v1/notes/{failed['id']}/extract", headers=APP).status_code == 202
    retried = reading(alice, failed["id"])
    assert retried["status"] == "extracted" and len(retried["items"]) == 3 and retried["error"] is None


def test_reply_in_the_wrong_shape_is_retried_once(alice, model):
    model.replies = ["not json", json.dumps(REPLY)]
    assert read_note(alice)["status"] == "extracted"
    model.replies = ["not json", "still not json", json.dumps(REPLY)]
    assert read_note(alice)["status"] == "failed"


def test_an_unexpected_error_does_not_leave_a_note_being_read(alice, model):
    model.replies = [RuntimeError("boom")]
    assert read_note(alice)["status"] == "failed"


def test_a_note_being_read_is_not_read_twice(app, alice, model, settings):
    note = read_note(alice)
    with connect(settings.database_path) as db:
        db.execute("UPDATE notes SET status = 'received' WHERE id = ?", (note["id"],))
    assert alice.post(f"/v1/notes/{note['id']}/extract", headers=APP).status_code == 409
    assert confirm(alice, note["id"], []).status_code == 409
    create_app(settings)  # a restart ends a reading that was cut off
    assert "interrupted" in reading(alice, note["id"])["error"]


def test_empty_and_long_notes_are_refused(alice, model):
    assert add_note(alice, "   ").status_code == 422
    error = add_note(alice, "word " * 2001).json()["error"]
    assert error["field"] == "text" and "2,000" in error["message"]


def test_typed_task_estimate_and_overdue(alice):
    task = alice.post(
        "/v1/tasks",
        json={"title": " Read chapter 4 ", "category": "study", "due_at": "2020-01-01"},
        headers=APP,
    ).json()
    assert (task["title"], task["source"], task["overdue"], task["estimate_assumed"]) == (
        "Read chapter 4",
        "typed",
        True,
        True,
    )
    url = f"/v1/tasks/{task['id']}"
    done = alice.patch(url, json={"status": "done", "estimate_hours": 2}, headers=APP).json()
    assert (done["overdue"], done["estimate_assumed"]) == (False, False)
    cleared = alice.patch(url, json={"due_at": None}, headers=APP).json()
    assert cleared["due_at"] is None and cleared["status"] == "done"


@pytest.mark.parametrize(
    "body",
    [
        {"title": "  ", "category": "work"},
        {"title": "x", "category": "work", "estimate_hours": 0},
    ],
)
def test_invalid_tasks_are_refused(alice, body):
    assert alice.post("/v1/tasks", json=body, headers=APP).status_code == 422


def test_writes_need_the_app_header(alice):
    assert alice.post("/v1/tasks", json={"title": "x", "category": "work"}).status_code == 403


def test_another_users_note_and_task_are_not_found(app, alice, google, model):
    note = read_note(alice)
    task = alice.post("/v1/tasks", json={"title": "x", "category": "work"}, headers=APP).json()
    bob = TestClient(app, follow_redirects=False)
    google.who = "bob"
    google.sign_in(bob)
    assert bob.get("/v1/tasks").json() == []
    assert bob.patch(f"/v1/tasks/{task['id']}", json={"status": "done"}, headers=APP).status_code == 404
    assert confirm(bob, note["id"], []).status_code == 404
    assert bob.post(f"/v1/notes/{note['id']}/extract", headers=APP).status_code == 404
    assert bob.get(f"/v1/notes/{note['id']}/reading").status_code == 404


def test_each_item_shows_the_line_it_came_from():
    long = "We met about the launch and agreed on many things. " * 3
    note = f"Priya: I saw the draft. I'll review it.\n{long}Ben will book the room. Then lunch."
    quotes = ["i'll  review it", "Ben will book the room", "Sipho will pay", ""]
    reply = {
        "title": "t",
        "summary": "s",
        "items": [item(f"Do {i}", source_quote=q) for i, q in enumerate(quotes)],
    }
    lines = [i["source_line"] for i in check_items(Extraction.model_validate(reply), note, "Alice")]
    assert lines == ["Priya: I saw the draft. I'll review it.", "Ben will book the room.", None, None]
