"""Profile and plan through the API."""

from fastapi.testclient import TestClient

from app.db.database import connect

APP = {"X-Cognify": "1"}


def test_profile_and_plan_api(app, client, google):
    google.sign_in(client)
    assert client.get("/v1/profile").json() is None
    assert client.get("/v1/plan/today").status_code == 409
    bad = client.put("/v1/profile", json={"kind": "both"}, headers=APP)
    assert bad.status_code == 422 and "working days" in bad.json()["error"]["message"]
    saved = client.put(
        "/v1/profile",
        json={"kind": "student", "timezone": "Africa/Johannesburg", "work_days": [1]},
        headers=APP,
    )
    assert saved.json()["work_days"] == [] and saved.json()["sleep_hours"] == 8
    client.post("/v1/tasks", json={"title": "x", "category": "study"}, headers=APP)
    assert client.get("/v1/plan/today").json()["tasks"][0]["reason"] == "No due date"
    other = TestClient(app, follow_redirects=False)
    google.who = "bob"
    google.sign_in(other)
    assert other.get("/v1/profile").json() is None


def test_week_offset_is_limited(client, google):
    google.sign_in(client)
    assert client.get("/v1/plan/week?offset=9").status_code == 422
    assert client.get("/v1/plan/week?offset=-53").status_code == 422


def test_a_finished_task_shows_on_the_day_it_was_done(client, google, settings):
    google.sign_in(client)
    client.put("/v1/profile", json={"kind": "student"}, headers=APP)
    task = client.post("/v1/tasks", json={"title": "Essay", "category": "study"}, headers=APP).json()

    def done(offset=0):
        week = client.get(f"/v1/plan/week?offset={offset}").json()
        return {d["date"]: d["done"] for d in week["days"] if d["done"]}

    def mark(status):
        client.patch(f"/v1/tasks/{task['id']}", json={"status": status}, headers=APP)

    assert done() == {}
    mark("done")
    assert list(done().values()) == [["Essay"]]
    with connect(settings.database_path) as db:
        db.execute("UPDATE tasks SET completed_at = datetime('now', '-7 days')")
    mark("done")  # marking it again keeps the first time
    assert done() == {} and list(done(-1).values()) == [["Essay"]]
    mark("open")
    assert done(-1) == {}
