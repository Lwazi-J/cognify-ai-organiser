from urllib.parse import parse_qs, urlparse

import pytest
from cryptography.fernet import Fernet
from fastapi.testclient import TestClient

from app.core import auth
from app.core.config import Settings
from app.main import create_app


@pytest.fixture
def settings(tmp_path):
    return Settings(
        google_client_id="client-id",
        google_client_secret="client-secret",
        session_secret="test-session-secret",
        token_key=Fernet.generate_key().decode(),
        database_path=str(tmp_path / "test.db"),
        base_url="http://testserver",
    )


@pytest.fixture
def app(settings):
    return create_app(settings)


@pytest.fixture
def client(app):
    return TestClient(app, follow_redirects=False)


@pytest.fixture
def google(monkeypatch):
    """Stand-in for Google. Set `who` and `scope` before signing in."""

    class Google:
        who = "alice"
        scope = f"openid email profile {auth.CALENDAR_SCOPE}"
        refresh_token = "refresh-secret"

        def sign_in(self, client):
            started = client.get("/auth/login")
            state = parse_qs(urlparse(started.headers["location"]).query)["state"][0]
            return client.get("/auth/callback", params={"code": "c", "state": state})

    fake = Google()

    def exchange(settings, code, verifier):
        tokens = {"id_token": fake.who, "scope": fake.scope}
        if fake.refresh_token:
            tokens["refresh_token"] = fake.refresh_token
        return tokens

    def verify(settings, token):
        return {
            "sub": token,
            "email": f"{token}@example.com",
            "name": token.title(),
            "email_verified": True,
        }

    monkeypatch.setattr(auth, "exchange_code", exchange)
    monkeypatch.setattr(auth, "verify_identity", verify)
    return fake
