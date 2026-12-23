"""Every screen and setting, beyond the main flows in test_screens.py."""

from datetime import date, timedelta

from playwright.sync_api import expect

from app.core import auth
from app.services import calendar

from .test_screens import save_note

HEADER = {"X-Cognify": "1"}


def add_task(page, title, **fields):
    page.request.post("/v1/tasks", data={"title": title, "category": "study", **fields}, headers=HEADER)


def sign_out(page):
    # Leave the app first: a request still running would be answered "signed out" and reload the page.
    page.goto("about:blank")
    page.context.clear_cookies()


def test_the_sign_in_screen_explains_and_reports_problems(page):
    sign_out(page)
    page.goto("/?error=cancelled")
    expect(page.get_by_role("alert")).to_contain_text("Sign-in was cancelled")
    expect(page.get_by_role("link", name="Sign in with Google")).to_be_visible()
    page.get_by_role("button", name="Light mode").click()
    expect(page.locator("html")).to_have_attribute("data-theme", "light")


def test_every_week_setting_is_saved(page):
    page.goto("/#/settings")
    page.get_by_text("I study").click()
    expect(page.get_by_text("Working days")).to_be_hidden()
    page.get_by_text("I work").click()
    page.get_by_text("Sat", exact=True).click()
    page.get_by_label("Work starts").fill("22:00")
    page.get_by_label("Work ends").fill("06:00")
    page.get_by_label("Sleep (hours)").fill("7.5")
    page.get_by_label("Getting ready (hours)").fill("0.5")
    page.get_by_label("Getting home after a night shift (hours)").fill("1.5")
    page.get_by_role("button", name="Save my week").click()
    expect(page.get_by_text("Saved. Today is planned around these hours.")).to_be_visible()
    page.reload()
    expect(page.get_by_role("radio", name="I work")).to_be_checked()
    expect(page.get_by_role("checkbox", name="Sat")).to_be_checked()
    expect(page.get_by_label("Work starts")).to_have_value("22:00")
    expect(page.get_by_label("Work ends")).to_have_value("06:00")
    expect(page.get_by_label("Sleep (hours)")).to_have_value("7.5")
    expect(page.get_by_label("Getting ready (hours)")).to_have_value("0.5")
    expect(page.get_by_label("Getting home after a night shift (hours)")).to_have_value("1.5")


def test_signing_out_returns_to_the_sign_in_screen(page):
    page.goto("/#/settings")
    expect(page.get_by_text("Google Calendar access: not allowed.")).to_be_visible()
    page.get_by_role("button", name="Sign out").click()
    expect(page.get_by_role("link", name="Sign in with Google")).to_be_visible()


def test_theme_and_sidebar_width_are_remembered(page):
    page.get_by_role("button", name="Light mode").click()
    handle = page.get_by_role("separator", name="Resize the sidebar")
    handle.press("ArrowRight")
    expect(handle).to_have_attribute("aria-valuenow", "266")
    page.reload()
    expect(page.locator("html")).to_have_attribute("data-theme", "light")
    expect(handle).to_have_attribute("aria-valuenow", "266")
    handle.dblclick()
    expect(handle).to_have_attribute("aria-valuenow", "250")


def test_more_opens_the_other_screens_on_a_phone(page):
    page.set_viewport_size({"width": 360, "height": 700})
    calendar_link = page.get_by_role("link", name="Calendar")
    expect(calendar_link).to_be_hidden()
    page.get_by_role("button", name="More").click()
    calendar_link.click()
    expect(page.get_by_role("heading", name="What is already booked")).to_be_visible()


def test_a_task_can_be_added_edited_grouped_and_finished(page):
    page.goto("/#/tasks")
    page.get_by_role("button", name="New task").click()
    form = page.get_by_role("form", name="Add task")  # "Group by" offers the same words
    form.get_by_label("Title").fill("Write the report")
    form.get_by_label("Due").fill((date.today() + timedelta(days=2)).isoformat())
    form.get_by_label("Priority").select_option("high")
    form.get_by_label("Module or project").fill("Databases")
    form.get_by_label("Takes (hours)").fill("2")
    form.get_by_label("Type").select_option("study")
    form.get_by_role("button", name="Save").click()
    expect(page.locator(".tasks li")).to_contain_text("high priority · 2 h")

    page.get_by_role("button", name="Write the report").click()
    page.get_by_label("Title").fill("Write the lab report")
    page.get_by_role("button", name="Save").click()

    page.get_by_role("button", name="work", exact=True).click()
    expect(page.locator(".tasks li")).to_have_count(0)
    page.get_by_role("button", name="study", exact=True).click()
    expect(page.locator(".tasks li")).to_have_count(1)

    page.get_by_label("Group by").select_option("group")
    page.get_by_role("button", name="Rename").click()
    page.get_by_label("New name for Databases").fill("Data")
    page.locator("form.actions").get_by_role("button", name="Rename").click()
    expect(page.locator("main h3")).to_contain_text("Data")

    done = page.get_by_role("checkbox", name="Done: Write the lab report")
    done.click()
    expect(done).to_be_hidden()
    page.get_by_label("Show done").check()
    expect(done).to_be_checked()
    page.get_by_role("button", name="Undo").click()
    expect(done).not_to_be_checked()


def test_today_ranks_tasks_and_marks_them_done(page):
    add_task(page, "Essay", due_at=date.today().isoformat())
    add_task(page, "Reading")
    page.reload()  # already on Today, which was drawn before the tasks were added
    expect(page.locator(".focus h2")).to_have_text("Essay")
    expect(page.locator(".queue")).to_contain_text("Reading")
    expect(page.locator(".bedtime .big")).to_be_visible()
    page.get_by_role("button", name="Done: Reading").click()
    expect(page.get_by_text("Nothing else in the queue.")).to_be_visible()
    page.get_by_role("button", name="Mark done").click()
    expect(page.get_by_text("Nothing is waiting")).to_be_visible()


def test_a_note_can_be_opened_and_deleted(page):
    save_note(page)
    page.goto("/#/ask")
    page.get_by_role("link", name="Stand-up").click()
    expect(page.locator(".original")).to_contain_text("Lerato will book the demo room")
    page.get_by_role("button", name="Delete note").click()
    expect(page.get_by_text("No saved notes yet.")).to_be_visible()
    page.goto("/#/tasks")
    expect(page.get_by_text("This note is no longer available")).to_be_visible()


def test_an_exam_timetable_is_checked_before_it_is_imported(page):
    page.goto("/#/calendar")
    expect(page.get_by_text("Cognify cannot read your calendar.")).to_be_visible()
    page.get_by_role("button", name="Exam timetable").click()
    page.get_by_label("or paste the timetable").fill("Databases and Networks exams")
    page.get_by_role("button", name="Read it").click()
    expect(page.get_by_text("Something could not be read.")).to_be_visible()
    page.get_by_role("button", name="Import 1").click()
    expect(page.get_by_text("Added 1 to your calendar and 1 to your tasks.")).to_be_visible()
    page.goto("/#/tasks")
    expect(page.locator(".tasks li")).to_contain_text("Databases exam")


def test_a_connected_google_calendar_is_shown(page, monkeypatch):
    day = date.today() + timedelta(days=2)
    event = {
        "summary": "Team meeting",
        "start": {"dateTime": f"{day}T09:00:00+00:00"},
        "end": {"dateTime": f"{day}T10:00:00+00:00"},
    }
    tokens = {"id_token": "alice", "scope": auth.CALENDAR_SCOPE, "refresh_token": "r"}
    monkeypatch.setattr(auth, "exchange_code", lambda *args: tokens)
    monkeypatch.setattr(calendar, "access_token", lambda *args: "token")
    monkeypatch.setattr(calendar, "list_events", lambda *args: [event])
    sign_out(page)
    page.goto("/")
    page.get_by_role("link", name="Sign in with Google").click()
    page.get_by_role("link", name="Calendar").click()
    page.get_by_role("button", name="Refresh").click()
    day_in_grid = page.get_by_role("button", name="Team meeting")
    if day.month != date.today().month:  # two days from now can be next month
        page.get_by_role("button", name="Next month").click()
    expect(day_in_grid.first).to_be_visible()


def test_each_tab_draws_its_own_view(page, tmp_path):
    day = date.today() + timedelta(days=3)  # where the stand-in model puts its exams
    lecture = tmp_path / "a.ics"
    lecture.write_text(
        "BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:test\nBEGIN:VEVENT\nUID:1\nSUMMARY:Dentist\n"
        f"DTSTART:{day:%Y%m%d}T090000Z\nDTEND:{day:%Y%m%d}T100000Z\nEND:VEVENT\nEND:VCALENDAR\n",
        encoding="utf-8",
    )
    page.goto("/#/calendar")
    page.locator("input[type=file]").set_input_files(lecture)
    page.get_by_role("button", name="Read it").click()
    page.get_by_role("button", name="Import 1").click()

    page.get_by_role("button", name="Exam timetable").click()
    page.get_by_label("or paste the timetable").fill("Databases exam")
    page.get_by_role("button", name="Read it").click()
    page.get_by_role("button", name="Import 1").click()
    page.get_by_role("button", name="Exam timetable").click()
    expect(page.locator(".bookings .agenda")).to_contain_text("Databases exam")
    expect(page.locator(".month")).not_to_contain_text("Dentist")

    page.get_by_role("button", name="Calendar file").click()
    if day.month != date.today().month:
        page.get_by_role("button", name="Next month").click()
    page.locator(".month-day", has_text="Dentist").click()
    expect(page.locator(".bookings .agenda")).to_contain_text("Dentist")
    expect(page.locator(".bookings .agenda")).to_contain_text("Databases exam")

    page.get_by_role("button", name="Class timetable").click()
    expect(page.get_by_role("region", name="Timetable")).to_be_visible()
    expect(page.get_by_text("No classes this week.")).to_be_visible()
    page.get_by_role("button", name="Next week").click()
    page.set_viewport_size({"width": 320, "height": 700})
    for tab in ("Class timetable", "Calendar file"):
        page.get_by_role("button", name=tab).click()
        extra = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        assert extra <= 0, f"{tab} is {extra}px too wide"


def test_tasks_are_boxed_by_what_matters_most(page):
    soon, later = (date.today() + timedelta(days=days) for days in (1, 30))
    add_task(page, "Essay", due_at=soon.isoformat(), priority="high")
    add_task(page, "Thesis", due_at=later.isoformat(), priority="high")
    add_task(page, "Reading", due_at=soon.isoformat())
    add_task(page, "Tidy up")
    page.goto("/#/tasks")
    for box, title in (
        ("Do now", "Essay"),
        ("Plan it", "Thesis"),
        ("Fit it in", "Reading"),
        ("Can wait", "Tidy up"),
    ):
        expect(page.get_by_role("region", name=box).locator("li")).to_contain_text(title)


def test_event_details_show_on_hover_and_stay_on_click(page):
    header = {"X-Cognify": "1"}
    page.request.post(
        "/v1/tasks", data={"title": "Long essay", "category": "study", "estimate_hours": 40}, headers=header
    )
    page.goto("/#/calendar")
    page.get_by_role("button", name="Exam timetable").click()
    page.get_by_label("or paste the timetable").fill("Databases exam")
    page.get_by_role("button", name="Read it").click()
    page.get_by_role("button", name="Import 1").click()
    page.get_by_role("button", name="Exam timetable").click()
    entry = page.locator(".month .booking").first
    card = page.get_by_role("tooltip")
    entry.hover()
    expect(card).to_contain_text("Module: Databases")
    page.locator("h1").hover()
    expect(card).to_be_hidden()
    entry.click()
    page.locator("h1").hover()
    expect(card).to_be_visible()
    page.keyboard.press("Escape")
    expect(card).to_be_hidden()
    entry.click()
    page.locator("h1").click()
    expect(card).to_be_hidden()

    page.goto("/#/week")
    page.locator(".timetable button.booking", has_text="Long essay").first.click()
    expect(card).to_contain_text("Study task")


def test_today_draws_the_time_left_as_a_grid_with_details(page):
    header = {"X-Cognify": "1"}
    profile = {"kind": "study", "timezone": "Africa/Johannesburg"}
    page.request.put("/v1/profile", data=profile, headers=header)
    add_task(page, "Essay", category="study", due_at=date.today().isoformat())
    page.reload()  # the fixture already opened Today, before there was a task
    expect(page.locator(".hero")).to_contain_text("Essay")
    block = page.locator(".timetable button.booking", has_text="Essay")
    # Late at night there is no time left before bed, and the screen says so instead.
    if block.count():
        block.first.hover()
        expect(page.get_by_role("tooltip")).to_contain_text("Study task")
    else:
        expect(page.get_by_text("Nothing is scheduled before bed.")).to_be_visible()
