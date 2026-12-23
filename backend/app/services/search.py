"""Find the notes that bear on a question, by meaning and by matching words."""

import json
import re
from itertools import zip_longest

from ..db.database import connect
from ..llm.client import LlmError

LIMIT = 5
# Notes without an embedding get one when a question is asked, a few at a time.
BACKFILL = 20
COMMON = set(
    "a about all am an and any are as at be been but by can could did do does for from "
    "had has have how i if in "
    "is it its me my of on or our should that the their them there they this to was we were what when where "
    "which who why will with would you your".split()
)


def embed_note(path: str, llm, note_id: int, title: str, text: str) -> list[float] | None:
    """Store the note's embedding. Without one the note is still found by its words."""
    try:
        vector = llm.embed(f"title: {title or 'none'} | text: {text}")
    except LlmError:
        return None
    with connect(path) as db:
        db.execute("UPDATE notes SET embedding = ? WHERE id = ?", (json.dumps(vector), note_id))
    return vector


def _by_words(path: str, user_id: int, question: str) -> list[int]:
    words = [w for w in re.findall(r"\w+", question.lower()) if len(w) > 1 and w not in COMMON]
    if not words:
        return []
    # Each word is quoted, so nothing typed is read as search syntax.
    query = " OR ".join(f'"{word}"*' for word in words[:20])
    with connect(path) as db:
        rows = db.execute(
            """SELECT n.id FROM notes_fts JOIN notes n ON n.id = notes_fts.rowid
               WHERE notes_fts MATCH ? AND n.user_id = ? ORDER BY rank LIMIT ?""",
            (query, user_id, LIMIT),
        ).fetchall()
    return [row["id"] for row in rows]


def _by_meaning(path: str, llm, user_id: int, question: str) -> list[int]:
    with connect(path) as db:
        rows = db.execute(
            "SELECT id, title, text, embedding FROM notes WHERE user_id = ? ORDER BY id DESC", (user_id,)
        ).fetchall()
    if not rows:
        return []
    try:
        asked = llm.embed(f"task: question answering | query: {question}")
    except LlmError:
        return []
    scored, filled = [], 0
    for row in rows:
        vector = json.loads(row["embedding"]) if row["embedding"] else None
        if vector is None and filled < BACKFILL:
            vector = embed_note(path, llm, row["id"], row["title"], row["text"])
            filled += 1
        if vector:
            # Both are of length one, so this is the cosine of the angle between them.
            scored.append((sum(a * b for a, b in zip(asked, vector, strict=True)), row["id"]))
    return [note_id for _, note_id in sorted(scored, reverse=True)[:LIMIT]]


def best_notes(path: str, llm, user_id: int, question: str) -> list[dict]:
    """Up to five saved notes, taking the best of each kind of match in turn."""
    pairs = zip_longest(_by_meaning(path, llm, user_id, question), _by_words(path, user_id, question))
    ids = list(dict.fromkeys(i for pair in pairs for i in pair if i is not None))[:LIMIT]
    with connect(path) as db:
        return [
            dict(
                db.execute(
                    "SELECT id, title, written_on, text FROM notes WHERE id = ? AND user_id = ?", (i, user_id)
                ).fetchone()
            )
            for i in ids
        ]
