import { Plus } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { addTask, changeTask, listTasks, today, type Task, type TaskFields } from "../api";
import Icon from "../components/Icon";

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

  const set = (change: Partial<TaskFields>) =>
    setEditing((current) => current && { ...current, fields: { ...current.fields, ...change } });

  const edit = ({ id, title, category, group_name, due_at, priority, estimate_hours }: Task) =>
    setEditing({ id, fields: { title, category, group_name, due_at, priority, estimate_hours } });

  const visible = tasks?.filter((task) => showDone || task.status === "open") ?? [];

  return (
    <>
      <div className="actions">
        <h1>Tasks</h1>
        <span className="spacer" />
        <label className="check">
          <input type="checkbox" checked={showDone} onChange={(e) => setShowDone(e.target.checked)} />
          Show done
        </label>
        <button type="button" className="ghost" onClick={() => setEditing({ fields: BLANK })}>
          <Icon icon={Plus} size={18} />Task
        </button>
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

      {SECTIONS.map((name) => {
        const group = visible.filter((task) => section(task) === name);
        if (group.length === 0) return null;
        return (
          <section key={name}>
            <h2>{name}</h2>
            <ul className="tasks">
              {group.map((task) => (
                <li key={task.id} className="card">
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
                        source(task),
                      ].filter(Boolean).join(" · ")}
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
