"""Create backend/.env with fresh secrets. Never overwrites an existing file."""

import secrets

from cryptography.fernet import Fernet

from .config import BACKEND_DIR


def main() -> None:
    path = BACKEND_DIR / ".env"
    if path.exists():
        print(f"{path} already exists; left unchanged.")
        return
    path.write_text(
        "GOOGLE_CLIENT_ID=\n"
        "GOOGLE_CLIENT_SECRET=\n"
        f"SESSION_SECRET={secrets.token_urlsafe(32)}\n"
        f"TOKEN_KEY={Fernet.generate_key().decode()}\n"
        "GEMINI_API_KEY=\n"
        "LLM_MODEL=\n"
        "DATABASE_PATH=cognify.db\n"
        "BASE_URL=http://localhost:8000\n",
        encoding="utf-8",
    )
    print(f"Created {path}. Add your Google client ID and secret to it.")


if __name__ == "__main__":
    main()
