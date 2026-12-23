from dataclasses import replace
from urllib.parse import parse_qs, urlparse

from cryptography.fernet import Fernet
from fastapi.testclient import TestClient

from app.core import auth
from app.db.database import connect
from app.main import create_app


def rows(settings, sql):
    with connect(settings.database_path) as db:
        return [dict(row) for row in db.execute(sql)]


def test_login_sends_state_pkce_and_read_only_calendar_scope(client):
    response = client.get("/auth/login")
    query = parse_qs(urlparse(response.headers["location"]).query)
    assert response.status_code == 302
    assert query["state"][0]
    assert query["code_challenge_method"] == ["S256"]
    assert auth.CALENDAR_SCOPE in query["scope"][0].split()
    assert query["redirect_uri"] == ["http://testserver/auth/callback"]


def test_login_without_google_settings_explains(settings):
    app = create_app(replace(settings, google_client_id=""))
    response = TestClient(app, follow_redirects=False).get("/auth/login")
    assert response.headers["location"] == "/?error=not_configured"


def test_sign_in_creates_user_and_encrypts_token(client, google, settings):
    assert google.sign_in(client).headers["location"] == "/"
    assert client.get("/v1/me").json() == {
        "name": "Alice",
        "email": "alice@example.com",
        "calendar_granted": True,
    }
    stored = rows(settings, "SELECT refresh_token_enc FROM google_tokens")[0]["refresh_token_enc"]
    assert b"refresh-secret" not in stored
    assert Fernet(settings.token_key).decrypt(stored) == b"refresh-secret"


def test_wrong_state_is_refused(client, google, settings):
    client.get("/auth/login")
    response = client.get("/auth/callback", params={"code": "c", "state": "wrong"})
    assert response.headers["location"] == "/?error=failed"
    assert client.get("/v1/me").status_code == 401
    assert rows(settings, "SELECT * FROM users") == []


def test_cancelled_sign_in(client):
    client.get("/auth/login")
    response = client.get("/auth/callback", params={"error": "access_denied"})
    assert response.headers["location"] == "/?error=cancelled"
    assert client.get("/v1/me").status_code == 401


def test_declined_calendar_still_signs_in(client, google, settings):
    google.scope = "openid email profile"
    google.sign_in(client)
    assert client.get("/v1/me").json()["calendar_granted"] is False
    assert rows(settings, "SELECT refresh_token_enc FROM google_tokens")[0]["refresh_token_enc"] is None


def test_second_sign_in_keeps_one_user_and_the_token(client, google, settings):
    google.sign_in(client)
    google.refresh_token = None
    google.sign_in(client)
    assert len(rows(settings, "SELECT * FROM users")) == 1
    assert rows(settings, "SELECT refresh_token_enc FROM google_tokens")[0]["refresh_token_enc"]


def test_each_session_sees_only_its_own_user(app, google):
    alice, bob = TestClient(app, follow_redirects=False), TestClient(app, follow_redirects=False)
    google.sign_in(alice)
    google.who = "bob"
    google.sign_in(bob)
    assert alice.get("/v1/me").json()["email"] == "alice@example.com"
    assert bob.get("/v1/me").json()["email"] == "bob@example.com"


def test_signed_out_error_shape(client):
    response = client.get("/v1/me")
    error = response.json()["error"]
    assert response.status_code == 401
    assert error["code"] == "not_signed_in"
    assert error["request_id"] == response.headers["X-Request-ID"]


def test_sign_out_needs_the_app_header_and_ends_access(client, google):
    google.sign_in(client)
    assert client.post("/auth/logout").status_code == 403
    assert client.get("/v1/me").status_code == 200
    assert client.post("/auth/logout", headers={"X-Cognify": "1"}).status_code == 204
    assert client.get("/v1/me").status_code == 401
