"""SQLite connection and schema (LLD section 3.1)."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id          INTEGER PRIMARY KEY,
    google_sub  TEXT NOT NULL UNIQUE,
    email       TEXT NOT NULL,
    name        TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS profiles (
    user_id      INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    kind         TEXT NOT NULL CHECK (kind IN ('student', 'employee', 'both')),
    work_days    TEXT NOT NULL DEFAULT '',
    work_start   TEXT,
    work_end     TEXT,
    sleep_hours  REAL NOT NULL DEFAULT 8,
    ready_hours  REAL NOT NULL DEFAULT 1,
    travel_hours REAL NOT NULL DEFAULT 1,
    timezone     TEXT NOT NULL DEFAULT 'UTC'
);

CREATE TABLE IF NOT EXISTS google_tokens (
    user_id           INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    refresh_token_enc BLOB,
    calendar_granted  INTEGER NOT NULL DEFAULT 0,
    last_read_at      TEXT
);

CREATE TABLE IF NOT EXISTS notes (
    id              INTEGER PRIMARY KEY,
    user_id         INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    text            TEXT NOT NULL,
    written_on      TEXT NOT NULL,
    title           TEXT NOT NULL DEFAULT '',
    summary         TEXT NOT NULL DEFAULT '',
    status          TEXT NOT NULL CHECK (status IN ('received', 'extracted', 'confirmed', 'failed')),
    candidates_json TEXT,
    error           TEXT,
    embedding       TEXT,
    created_at      TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS tasks (
    id             INTEGER PRIMARY KEY,
    user_id        INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title          TEXT NOT NULL,
    owner          TEXT,
    is_mine        INTEGER NOT NULL DEFAULT 1,
    category       TEXT NOT NULL CHECK (category IN ('work', 'study')),
    group_name     TEXT,
    due_at         TEXT,
    due_phrase     TEXT,
    priority       TEXT NOT NULL DEFAULT 'medium' CHECK (priority IN ('high', 'medium', 'low')),
    estimate_hours REAL,
    status         TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'done')),
    source         TEXT NOT NULL CHECK (source IN ('note', 'exam', 'typed')),
    note_id        INTEGER REFERENCES notes(id) ON DELETE SET NULL,
    import_id      INTEGER REFERENCES imports(id),
    completed_at   TEXT,
    created_at     TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS commitments (
    id         INTEGER PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title      TEXT NOT NULL,
    starts_at  TEXT NOT NULL,
    ends_at    TEXT NOT NULL,
    all_day    INTEGER NOT NULL DEFAULT 0,
    kind       TEXT NOT NULL CHECK (kind IN ('event', 'class', 'exam')),
    source     TEXT NOT NULL CHECK (source IN ('google', 'file')),
    group_name TEXT,
    import_id  INTEGER REFERENCES imports(id),
    UNIQUE (user_id, source, title, starts_at, ends_at)
);

CREATE TABLE IF NOT EXISTS imports (
    id           INTEGER PRIMARY KEY,
    user_id      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    type         TEXT NOT NULL CHECK (type IN ('calendar', 'class', 'exam')),
    status       TEXT NOT NULL CHECK (status IN ('preview', 'imported', 'discarded')),
    entries_json TEXT NOT NULL
);

CREATE VIRTUAL TABLE IF NOT EXISTS notes_fts
    USING fts5(title, text, content='notes', content_rowid='id');

CREATE TRIGGER IF NOT EXISTS notes_fts_insert AFTER INSERT ON notes BEGIN
    INSERT INTO notes_fts (rowid, title, text) VALUES (new.id, new.title, new.text);
END;
CREATE TRIGGER IF NOT EXISTS notes_fts_delete AFTER DELETE ON notes BEGIN
    INSERT INTO notes_fts (notes_fts, rowid, title, text)
    VALUES ('delete', old.id, old.title, old.text);
END;
CREATE TRIGGER IF NOT EXISTS notes_fts_update AFTER UPDATE ON notes BEGIN
    INSERT INTO notes_fts (notes_fts, rowid, title, text)
    VALUES ('delete', old.id, old.title, old.text);
    INSERT INTO notes_fts (rowid, title, text) VALUES (new.id, new.title, new.text);
END;
"""

# Columns added after the first release. A database made before them gets them at start-up.
ADDED_COLUMNS = [
    ("commitments", "import_id", "INTEGER REFERENCES imports(id)"),
    ("tasks", "import_id", "INTEGER REFERENCES imports(id)"),
    ("notes", "error", "TEXT"),
    ("notes", "embedding", "TEXT"),
    ("tasks", "completed_at", "TEXT"),
]


@contextmanager
def connect(path: str) -> Iterator[sqlite3.Connection]:
    """Open a connection; commit on success, roll back on error, always close."""
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def init_db(path: str) -> None:
    with connect(path) as connection:
        connection.executescript(SCHEMA)
        for table, column, definition in ADDED_COLUMNS:
            present = [row["name"] for row in connection.execute(f"PRAGMA table_info({table})")]
            if column not in present:
                connection.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
