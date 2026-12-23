import { Plus } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { addTask, changeTask, listTasks, renameGroup, type Task, type TaskFields } from "../../api";
import { today } from "../../lib/dates";

const BLANK: TaskFields = {
  title: "", category: "work", group_name: null, due_at: null, priority: "medium", estimate_hours: null,
};

function section(task: Task): string {
  if (task.status === "done") return "Done";
  if (!task.due_at) return "No date";
  if (task.overdue) return "Overdue";
  const inAWeek = new Date(today());
  inAWeek.setDate(inAWeek.getDate() + 7);
  return task.due_at.slice(0, 10) <= inAWeek.toISOString().slice(0, 10) ? "Next 7 days" : "Later";
}

const SECTIONS = ["Overdue", "Next 7 days", "Later", "No date", "Done"];

function source(task: Task): string {
  if (task.source === "typed") return "Typed in";
  if (task.source === "exam") return "Timetable";
  return task.note_title ?? "This note is no longer available";
}

export default function Tasks() {
  const [tasks, setTasks] = useState<Task[]>();
  const [error, setError] = useState("");
  const [showDone, setShowDone] = useState(false);
  const [editing, setEditing] = useState<{ id?: number; fields: TaskFields }>();
  const [undo, setUndo] = useState<Task>();
  const [filter, setFilter] = useState<"all" | Task["category"]>("all");
  const [byGroup, setByGroup] = useState(false);
  const [renaming, setRenaming] = useState<{ old: string; name: string }>();

  const load = () => listTasks().then(setTasks).catch((failure: Error) => setError(failure.message));
  useEffect(() => { load(); }, []);

  async function setStatus(task: Task, status: Task["status"]) {
    setError("");
    const before = tasks;
    setTasks((current) => current?.map((t) => (t.id === task.id ? { ...t, status } : t)));
    try {
      await changeTask(task.id, { status });
      setUndo(status === "done" ? task : undefined);
      await load();
    } catch (failure) {
      setTasks(before);
      setError((failure as Error).message);
    }
  }

  async function save(event: FormEvent) {
    event.preventDefault();
    if (!editing) return;
    setError("");
    try {
      if (editing.id) await changeTask(editing.id, editing.fields);
      else await addTask(editing.fields);
      setEditing(undefined);
      await load();
    } catch (failure) {
      setError((failure as Error).message);
    }
  }

  async function rename(event: FormEvent) {
    event.preventDefault();
    if (!renaming) return;
    setError("");
    try {
      await renameGroup(renaming.old, renaming.name);
      setRenaming(undefined);
      await load();
    } catch (failure) {
      setError((failure as Error).message);
    }
  }

  const set = (change: Partial<TaskFields>) =>
    setEditing((current) => current && { ...current, fields: { ...current.fields, ...change } });

  const edit = ({ id, title, category, group_name, due_at, priority, estimate_hours }: Task) =>
    setEditing({ id, fields: { title, category, group_name, due_at, priority, estimate_hours } });

  const visible = tasks?.filter(
    (task) => (showDone || task.status === "open") && (filter === "all" || task.category === filter),
  ) ?? [];

  return (
    <>
      <header className="page split">
        <div>
          <p className="eyebrow">{tasks ? `${tasks.filter((t) => t.status === "open").length} open` : "Your list"}</p>
          <h1>Tasks</h1>
        </div>
        <button type="button" className="primary" onClick={() => setEditing({ fields: BLANK })}>
          <Plus size={18} aria-hidden="true" />New task
        </button>
      </header>

      <div className="actions">
        <div className="segmented" role="group" aria-label="Filter by type">
          {(["all", "work", "study"] as const).map((value) => (
            <button key={value} type="button" aria-pressed={filter === value} onClick={() => setFilter(value)}>
              {value}
            </button>
          ))}
        </div>
        <span className="spacer" />
        <label className="check">
          Group by
          <select value={byGroup ? "group" : "due"} onChange={(e) => setByGroup(e.target.value === "group")}>
            <option value="due">Due date</option>
            <option value="group">Module or project</option>
          </select>
        </label>
        <label className="check">
          <input type="checkbox" checked={showDone} onChange={(e) => setShowDone(e.target.checked)} />
          Show done
        </label>
      </div>

      {error && <p role="alert" className="notice">{error}</p>}
      {undo && (
        <p role="status">
          Marked “{undo.title}” done. <button type="button" className="link" onClick={() => setStatus(undo, "open")}>Undo</button>
        </p>
      )}

      {editing && (
        <form className="card item" onSubmit={save} aria-label={editing.id ? "Edit task" : "Add task"}>
          <label className="wide">Title
            <input autoFocus required maxLength={300} value={editing.fields.title} onChange={(e) => set({ title: e.target.value })} />
          </label>
          <label>Due
            <input type="date" value={editing.fields.due_at?.slice(0, 10) ?? ""} onChange={(e) => set({ due_at: e.target.value || null })} />
          </label>
          <label>Priority
            <select value={editing.fields.priority} onChange={(e) => set({ priority: e.target.value as TaskFields["priority"] })}>
              <option value="high">High</option>
              <option value="medium">Medium</option>
              <option value="low">Low</option>
            </select>
          </label>
          <label>Module or project
            <input maxLength={100} value={editing.fields.group_name ?? ""} onChange={(e) => set({ group_name: e.target.value || null })} />
          </label>
          <label>Takes (hours)
            <input type="number" min="0.25" max="100" step="0.25" placeholder="1" value={editing.fields.estimate_hours ?? ""}
              onChange={(e) => set({ estimate_hours: e.target.value ? Number(e.target.value) : null })} />
          </label>
          <label>Type
            <select value={editing.fields.category} onChange={(e) => set({ category: e.target.value as TaskFields["category"] })}>
              <option value="work">Work</option>
              <option value="study">Study</option>
            </select>
          </label>
          <div className="actions wide">
            <span className="spacer" />
            <button type="button" className="ghost" onClick={() => setEditing(undefined)}>Cancel</button>
            <button type="submit" className="primary">Save</button>
          </div>
        </form>
      )}

      {!tasks && !error && <p role="status">Loading…</p>}
      {tasks && visible.length === 0 && (
        <p className="muted">Nothing to do yet. <a href="#/add">Add a note</a> or add a task.</p>
      )}

      {(byGroup
        ? [...new Set(visible.map((task) => task.group_name ?? ""))].sort((x, y) => (x ? (y ? x.localeCompare(y) : -1) : 1))
        : SECTIONS
      ).map((name) => {
        const group = visible.filter((task) => (byGroup ? (task.group_name ?? "") : section(task)) === name);
        if (group.length === 0) return null;
        return (
          <section key={name}>
            <h3>
              {name || "Ungrouped"} <span className="count">{group.length}</span>
              {byGroup && name && (
                <button type="button" className="link rename" onClick={() => setRenaming({ old: name, name })}>Rename</button>
              )}
            </h3>
            {byGroup && renaming?.old === name && (
              <form className="actions" onSubmit={rename}>
                <input autoFocus required maxLength={100} aria-label={`New name for ${name}`} value={renaming.name}
                  onChange={(e) => setRenaming({ ...renaming, name: e.target.value })} />
                <button type="submit" className="primary">Rename</button>
                <button type="button" className="ghost" onClick={() => setRenaming(undefined)}>Cancel</button>
              </form>
            )}
            <ul className="tasks">
              {group.map((task) => (
                <li key={task.id} className={`card ${task.category}${task.status === "done" ? " completed" : ""}`}>
                  <input type="checkbox" aria-label={`Done: ${task.title}`} checked={task.status === "done"}
                    onChange={(e) => setStatus(task, e.target.checked ? "done" : "open")} />
                  <div>
                    <button type="button" className="link title" onClick={() => edit(task)}>{task.title}</button>
                    <p className="muted small">
                      {[
                        task.due_at ? `Due ${task.due_at.slice(0, 10)}` : "No date",
                        `${task.priority} priority`,
                        task.estimate_assumed ? "1 h assumed" : `${task.estimate_hours} h`,
                        !task.is_mine && `Owner: ${task.owner ?? "someone else"}`,
                        !task.note_id && source(task),
                      ].filter(Boolean).join(" · ")}
                      {task.note_id && <> · <a href={`#/note/${task.note_id}`}>{source(task)} ›</a></>}
                    </p>
                  </div>
                  <span className={`chip ${task.category}`}>{task.category}</span>
                </li>
              ))}
            </ul>
          </section>
        );
      })}
    </>
  );
}
