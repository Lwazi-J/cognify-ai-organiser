"""Settings read from environment variables (backend/.env)."""

import os
from dataclasses import dataclass
from pathlib import Path

from cryptography.fernet import Fernet
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    google_client_id: str
    google_client_secret: str
    session_secret: str
    token_key: str
    database_path: str
    base_url: str
    gemini_api_key: str = ""
    llm_model: str = "gemini-3.5-flash-lite"

    @property
    def redirect_uri(self) -> str:
        return f"{self.base_url}/auth/callback"

    @property
    def google_configured(self) -> bool:
        return bool(self.google_client_id and self.google_client_secret)


def load_settings() -> Settings:
    load_dotenv(BACKEND_DIR / ".env")
    session_secret = os.getenv("SESSION_SECRET", "")
    token_key = os.getenv("TOKEN_KEY", "")
    if not session_secret or not token_key:
        raise RuntimeError(
            "SESSION_SECRET and TOKEN_KEY are missing. Run: python -m app.setup_env"
        )
    try:
        Fernet(token_key)
    except ValueError as error:
        raise RuntimeError("TOKEN_KEY is not a valid Fernet key.") from error

    database_path = Path(os.getenv("DATABASE_PATH") or "cognify.db")
    if not database_path.is_absolute():
        database_path = BACKEND_DIR / database_path

    return Settings(
        google_client_id=os.getenv("GOOGLE_CLIENT_ID", ""),
        google_client_secret=os.getenv("GOOGLE_CLIENT_SECRET", ""),
        session_secret=session_secret,
        token_key=token_key,
        database_path=str(database_path),
        base_url=(os.getenv("BASE_URL") or "http://localhost:8000").rstrip("/"),
        gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
        llm_model=os.getenv("LLM_MODEL") or "gemini-3.5-flash-lite",
    )
