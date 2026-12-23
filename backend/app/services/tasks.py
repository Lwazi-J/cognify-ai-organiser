"""The one task list."""

from datetime import date

from ..core.errors import ApiError
from ..db.database import connect
from ..schemas.tasks import TaskChange, TaskFields

SELECT = """SELECT t.*, n.title AS note_title FROM tasks t
            LEFT JOIN notes n ON n.id = t.note_id WHERE t.user_id = ?"""


def present(row) -> dict:
    task = dict(row)
    del task["user_id"]
    task["is_mine"] = bool(task["is_mine"])
    # Overdue is worked out from the date; it is not a stored state.
    task["overdue"] = bool(
        task["status"] == "open" and task["due_at"] and task["due_at"][:10] < date.today().isoformat()
    )
    task["estimate_assumed"] = task["estimate_hours"] is None
    return task


def insert(
    db, user_id: int, task: TaskFields, source: str, note_id: int | None = None, import_id: int | None = None
) -> int:
    return db.execute(
        """INSERT INTO tasks (user_id, title, owner, is_mine, category, group_name, due_at,
                              due_phrase, priority, estimate_hours, source, note_id, import_id)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            user_id,
            task.title,
            task.owner or None,
            int(getattr(task, "is_mine", True)),
            task.category,
            task.group_name or None,
            task.due_at.isoformat() if task.due_at else None,
            getattr(task, "due_phrase", None),
            task.priority,
            task.estimate_hours,
            source,
            note_id,
            import_id,
        ),
    ).lastrowid


def get(db, user_id: int, task_id: int) -> dict:
    row = db.execute(f"{SELECT} AND t.id = ?", (user_id, task_id)).fetchone()
    if not row:
        raise ApiError(404, "not_found", "That task does not exist.")
    return present(row)


def list_all(path: str, user_id: int) -> list[dict]:
    order = """ORDER BY t.status DESC, t.due_at IS NULL, t.due_at,
               CASE t.priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END, t.id"""
    with connect(path) as db:
        return [present(row) for row in db.execute(f"{SELECT} {order}", (user_id,))]


def add(path: str, user_id: int, task: TaskFields) -> dict:
    with connect(path) as db:
        return get(db, user_id, insert(db, user_id, task, source="typed"))


def rename_group(path: str, user_id: int, old: str, new: str) -> int:
    """Move every task, and matching class or exam, to the new name. Returns tasks moved."""
    with connect(path) as db:
        moved = db.execute(
            "UPDATE tasks SET group_name = ? WHERE user_id = ? AND group_name = ?", (new, user_id, old)
        ).rowcount
        if not moved:
            raise ApiError(404, "not_found", "That group does not exist.")
        # Exams are matched to tasks by this name, so they move too.
        db.execute(
            "UPDATE commitments SET group_name = ? WHERE user_id = ? AND group_name = ?", (new, user_id, old)
        )
    return moved


def change(path: str, user_id: int, task_id: int, changes: TaskChange) -> dict:
    values = changes.model_dump(exclude_unset=True, mode="json")
    with connect(path) as db:
        get(db, user_id, task_id)  # 404 unless it is this user's task
        if "status" in values:
            # When it was finished, for the week view. Marking it done again keeps the first time.
            moment = "COALESCE(completed_at, CURRENT_TIMESTAMP)" if values["status"] == "done" else "NULL"
            db.execute(
                f"UPDATE tasks SET completed_at = {moment} WHERE id = ? AND user_id = ?", (task_id, user_id)
            )
        if values:
            # Column names come from TaskChange's fields only; values are bound.
            columns = ", ".join(f"{name} = ?" for name in values)
            db.execute(
                f"UPDATE tasks SET {columns} WHERE id = ? AND user_id = ?",
                (*values.values(), task_id, user_id),
            )
        return get(db, user_id, task_id)
