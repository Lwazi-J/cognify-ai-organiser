"""A real server and browser, with stand-ins for Google and the model.

The app has no test sign-in. Its own login and callback run; only Google's two ends are replaced.
"""

import json
import os
import socket
import threading
import time
from datetime import date, timedelta

import pytest
import uvicorn
from cryptography.fernet import Fernet
from fastapi.responses import RedirectResponse
from fastapi.routing import APIRoute
from playwright.sync_api import expect, sync_playwright

from app.core import auth
from app.core.config import Settings
from app.llm.client import LlmError
from app.main import WEB_DIST, create_app

# A busy computer can take longer than the default five seconds.
expect.set_options(timeout=15_000)
NOTE = "Stand-up: Lerato will book the demo room."


class FakeModel:
    """Set `fail` to make the next reading fail."""

    fail = False

    def embed(self, text):
        return [1.0, 0.0]

    def generate_json(self, instructions, content, schema):
        if schema["title"] == "Timetable":
            day = (date.today() + timedelta(days=3)).isoformat()
            entry = {"date": day, "weekday": "", "start": "09:00", "end": "11:00", "group_name": "Databases"}
            # The second has no end time, as an unreadable cell would.
            entries = [{**entry, "title": "Databases exam"}, {**entry, "title": "Networks exam", "end": ""}]
            return json.dumps({"entries": entries})
        if "Question:" in content:
            note_id = int(content.split("Note id ")[1].split(",")[0])
            return json.dumps({"found": True, "answer": "Lerato will.", "note_ids": [note_id]})
        if self.fail:
            self.fail = False
            raise LlmError("quota")
        item = {
            "title": "Book the demo room",
            "source_quote": "Lerato will book the demo room",
            "owner": "",
            "owner_phrase": "",
            "due_date": "",
            "due_phrase": "",
            "category": "work",
            "group_name": "Demo",
        }
        return json.dumps({"title": "Stand-up", "summary": "One action.", "items": [item]})


@pytest.fixture
def server(tmp_path, monkeypatch):
    if not WEB_DIST.is_dir():
        pytest.fail("Build the web app first: npm run build, in frontend/")
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    settings = Settings(
        google_client_id="client-id",
        google_client_secret="client-secret",
        session_secret="test-session-secret",
        token_key=Fernet.generate_key().decode(),
        database_path=str(tmp_path / "e2e.db"),
        base_url=base,
    )
    monkeypatch.setattr(auth, "AUTH_URL", f"{base}/_google")
    monkeypatch.setattr(auth, "exchange_code", lambda *args: {"id_token": "alice", "scope": "openid email"})
    monkeypatch.setattr(
        auth,
        "verify_identity",
        lambda *args: {"sub": "alice", "email": "alice@example.com", "name": "Alice", "email_verified": True},
    )
    app = create_app(settings)
    app.state.llm = FakeModel()

    def google(state: str):
        return RedirectResponse(f"/auth/callback?code=c&state={state}")

    app.router.routes.insert(0, APIRoute("/_google", google))
    running = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    thread = threading.Thread(target=running.run, daemon=True)
    thread.start()
    deadline = time.monotonic() + 10
    while not running.started:
        assert time.monotonic() < deadline, "the server did not start"
        time.sleep(0.05)
    yield base, app
    running.should_exit = True
    thread.join(timeout=10)


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as playwright:
        # E2E_BROWSER_CHANNEL=msedge uses the installed Edge, with nothing to download.
        found = playwright.chromium.launch(channel=os.getenv("E2E_BROWSER_CHANNEL") or None)
        yield found
        found.close()


@pytest.fixture
def page(browser, server):
    """A signed-in user who has set up their week. Any error thrown by the page fails the test."""
    context = browser.new_context(base_url=server[0], viewport={"width": 1280, "height": 800})
    opened = context.new_page()
    errors = []
    opened.on("pageerror", lambda error: errors.append(str(error)))
    opened.on("dialog", lambda dialog: dialog.accept())
    opened.goto("/")
    opened.get_by_role("link", name="Sign in with Google").click()
    opened.get_by_role("button", name="Save my week").click()
    # The button changes its text while saving, so wait for Today itself: the save is then done.
    expect(opened.locator(".hero")).to_be_visible()
    yield opened
    context.close()
    assert errors == []
