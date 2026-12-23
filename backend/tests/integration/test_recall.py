"""Saved notes, questions about them and group names."""

import json
import re

from fastapi.testclient import TestClient

from app.db.database import connect
from app.llm.client import LlmError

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
