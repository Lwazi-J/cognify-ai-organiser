"""The main things a user does, in a real browser."""

from datetime import date, timedelta

from playwright.sync_api import expect

from .conftest import NOTE


def add_note(page):
    page.goto("/#/add")
    page.get_by_label("Meeting notes or a transcript").fill(NOTE)
    page.get_by_role("button", name="Read my note").click()


def save_note(page):
    add_note(page)
    page.get_by_role("button", name="Save tasks").click()
    expect(page.get_by_text("Saved 1 task.")).to_be_visible()


def test_a_note_becomes_a_task_that_can_be_done(page):
    add_note(page)
    expect(page.locator(".source")).to_contain_text("Lerato will book the demo room")
    page.get_by_role("button", name="Save tasks").click()
    expect(page.get_by_text("Saved 1 task.")).to_be_visible()
    page.goto("/#/tasks")
    page.get_by_role("checkbox", name="Done: Book the demo room").click()
    expect(page.get_by_text("Marked “Book the demo room” done.")).to_be_visible()


def test_a_failed_reading_keeps_the_text_and_can_be_retried(page, server):
    server[1].state.llm.fail = True
    add_note(page)
    expect(page.get_by_role("alert")).to_contain_text("Your text is saved")
    page.reload()
    expect(page.get_by_label("Meeting notes or a transcript")).to_have_value(NOTE)
    page.get_by_role("button", name="Read my note").click()
    expect(page.get_by_role("button", name="Save tasks")).to_be_visible()


def test_review_edits_survive_leaving_the_screen(page):
    add_note(page)
    action = page.get_by_label("Action")
    action.fill("Book the big room")
    page.goto("/#/tasks")
    page.goto("/#/add")
    expect(action).to_have_value("Book the big room")
    page.reload()
    expect(action).to_have_value("Book the big room")
    page.get_by_role("button", name="Discard").click()
    add_note(page)
    expect(action).to_have_value("Book the demo room")


def test_a_question_is_answered_with_its_note(page):
    save_note(page)
    page.goto("/#/ask")
    page.get_by_label("Your question").fill("Who books the room?")
    page.get_by_label("Your question").press("Enter")
    expect(page.get_by_text("Lerato will.")).to_be_visible()


def test_an_imported_calendar_file_can_be_removed(page, tmp_path):
    day = (date.today() + timedelta(days=3)).strftime("%Y%m%d")
    calendar = tmp_path / "events.ics"
    calendar.write_text(
        "BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:test\nBEGIN:VEVENT\nUID:1\nSUMMARY:Dentist\n"
        f"DTSTART:{day}T090000Z\nDTEND:{day}T100000Z\nEND:VEVENT\nEND:VCALENDAR\n",
        encoding="utf-8",
    )
    page.goto("/#/calendar")
    page.locator("input[type=file]").set_input_files(calendar)
    page.get_by_role("button", name="Read it").click()
    page.get_by_role("button", name="Import 1").click()
    expect(page.locator("li.imported")).to_contain_text("Dentist")
    page.get_by_role("button", name="Remove").click()
    expect(page.get_by_text("Nothing booked yet.")).to_be_visible()


def test_the_week_moves_forward_and_back(page):
    header = {"X-Cognify": "1"}
    task = page.request.post("/v1/tasks", data={"title": "Essay", "category": "study"}, headers=header).json()
    page.request.patch(f"/v1/tasks/{task['id']}", data={"status": "done"}, headers=header)
    page.goto("/#/week")
    expect(page.locator(".eyebrow")).to_have_text("This week", ignore_case=True)
    expect(page.locator(".timetable .done")).to_contain_text("Essay")
    page.get_by_role("button", name="Next week").click()
    expect(page.locator(".eyebrow")).to_have_text("Next week", ignore_case=True)
    page.get_by_role("button", name="This week").click()
    page.get_by_role("button", name="Previous week").click()
    expect(page.get_by_text("A past week shows your bookings and the tasks you finished.")).to_be_visible()


def test_no_screen_scrolls_sideways_on_a_phone(page):
    save_note(page)
    # The narrowest common phone; fonts differ between systems, so leave no slack.
    page.set_viewport_size({"width": 320, "height": 700})
    for path in ("today", "week", "tasks", "add", "ask", "calendar", "settings"):
        page.goto(f"/#/{path}")
        expect(page.locator("main.content h1").first).to_be_visible()
        extra = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        assert extra <= 0, f"{path} is {extra}px too wide"
