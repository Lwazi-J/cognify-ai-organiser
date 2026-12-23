import { Plus, Sparkles } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { ApiError, confirmNote, getReading, readNote, retryNote, type Candidate, type ReadNote } from "../../api";
import { today } from "../../lib/dates";
import Icon from "../../components/Icon";
import { forgetNote, loadDraft, pendingId, saveDraft, setPending, type Row } from "./draft";

let nextKey = 0;
const toRow = (item: Candidate): Row => ({ ...item, keep: true, key: nextKey++ });

export default function AddNote() {
  const [text, setText] = useState("");
  const [writtenOn, setWrittenOn] = useState(today);
  const [busy, setBusy] = useState(false);
  const [waiting, setWaiting] = useState(pendingId);
  const [error, setError] = useState("");
  const [savedNote, setSavedNote] = useState<{ id: number; text: string; writtenOn: string }>();
  const [note, setNote] = useState<ReadNote>();
  const [rows, setRows] = useState<Row[]>([]);
  const [edited, setEdited] = useState(false);
  const [done, setDone] = useState("");

  useEffect(() => {
    if (waiting === undefined) return;
    let current = true;
    let timer: number | undefined;
    const check = async () => {
      try {
        const found = await getReading(waiting);
        if (!current) return;
        setText(found.text);
        setWrittenOn(found.written_on);
        setSavedNote({ id: found.id, text: found.text, writtenOn: found.written_on });
        if (found.status === "received") {
          timer = window.setTimeout(check, 1500);
          return;
        }
        if (found.status === "extracted") {
          setNote(found);
          const draft = loadDraft(found.id);
          // Fresh keys, so that rows added later cannot share one.
          setRows(draft ? draft.map((row) => ({ ...row, key: nextKey++ })) : found.items.map(toRow));
          setEdited(!!draft);
          setError("");
        } else if (found.status === "failed") {
          setError(found.error ?? "Could not read the note.");
        } else {
          forget();
          setText("");
        }
        setWaiting(undefined);
      } catch (failure) {
        if (!current) return;
        if (failure instanceof ApiError && failure.status === 404) {
          forget();
          setWaiting(undefined);
          return;
        }
        setError((failure as Error).message);
        timer = window.setTimeout(check, 3000);
      }
    };
    check();
    return () => {
      current = false;
      window.clearTimeout(timer);
    };
  }, [waiting]);

  useEffect(() => {
    if (note && edited) saveDraft(note.id, rows);
  }, [note, rows, edited]);

  function forget() {
    forgetNote();
    setSavedNote(undefined);
  }

  async function read(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError("");
    setDone("");
    try {
      // Retry the stored note unless the user has changed the text or date since.
      const unchanged = savedNote && savedNote.text === text && savedNote.writtenOn === writtenOn;
      const { id } = unchanged ? await retryNote(savedNote.id) : await readNote(text, writtenOn);
      setPending(id);
      setWaiting(id);
    } catch (failure) {
      setError((failure as Error).message);
    } finally {
      setBusy(false);
    }
  }

  function update(key: number, change: Partial<Row>) {
    setEdited(true);
    setRows((current) => current.map((row) => (row.key === key ? { ...row, ...change } : row)));
  }

  function addRow() {
    setEdited(true);
    setRows((current) => [
      ...current,
      toRow({
        title: "", owner: "Me", is_mine: true, category: "work", group_name: null,
        due_at: null, due_phrase: null, priority: "medium", estimate_hours: null,
      }),
    ]);
  }

  function discard() {
    if (edited && !window.confirm("Discard your changes to these items?")) return;
    setNote(undefined);
    forget();
  }

  async function save(event: FormEvent) {
    event.preventDefault();
    if (!note) return;
    setBusy(true);
    setError("");
    try {
      const items = rows.filter((row) => row.keep).map(({ keep, key, ...item }) => item);
      const tasks = await confirmNote(note.id, items);
      setNote(undefined);
      forget();
      setText("");
      setDone(`Saved ${tasks.length} task${tasks.length === 1 ? "" : "s"}.`);
    } catch (failure) {
      setError((failure as Error).message);
    } finally {
      setBusy(false);
    }
  }

  if (note) {
    return (
      <form onSubmit={save}>
        <header className="page">
          <p className="eyebrow">Step 2 of 2</p>
          <h1>Check before saving</h1>
        </header>
        <section className="card summary">
          <p className="label">Summary</p>
          <p>{note.summary}</p>
        </section>
        {rows.length === 0 && <p>No action items found.</p>}
        {rows.map((row) => (
          <fieldset key={row.key} className={`card item ${row.category}${row.keep ? "" : " skipped"}`}>
            <label className="check">
              <input type="checkbox" checked={row.keep} onChange={(e) => update(row.key, { keep: e.target.checked })} />
              Keep
            </label>
            {row.source_line && (
              <p className="source wide"><span className="label">From your note</span>{row.source_line}</p>
            )}
            {row.source_line === null && (
              <p className="source wide muted">No matching line was found in your note. Check this one carefully.</p>
            )}
            <label className="wide">
              Action
              <input value={row.title} required={row.keep} maxLength={300}
                onChange={(e) => update(row.key, { title: e.target.value })} />
            </label>
            <label>
              Owner
              <input value={row.owner ?? ""} placeholder="no owner" maxLength={100}
                onChange={(e) => update(row.key, { owner: e.target.value || null })} />
            </label>
            <label className="check">
              <input type="checkbox" checked={row.is_mine} onChange={(e) => update(row.key, { is_mine: e.target.checked })} />
              Mine
            </label>
            <label>
              <span>Due {row.due_phrase && <span className="muted">“{row.due_phrase}”</span>}</span>
              <input type="date" value={row.due_at ?? ""}
                onChange={(e) => update(row.key, { due_at: e.target.value || null, due_phrase: null })} />
            </label>
            <label>
              Module or project
              <input value={row.group_name ?? ""} maxLength={100}
                onChange={(e) => update(row.key, { group_name: e.target.value || null })} />
            </label>
            <label>
              Type
              <select value={row.category} onChange={(e) => update(row.key, { category: e.target.value as Row["category"] })}>
                <option value="work">Work</option>
                <option value="study">Study</option>
              </select>
            </label>
          </fieldset>
        ))}
        {error && <p role="alert" className="notice">{error}</p>}
        <div className="actions">
          <button type="button" className="ghost" onClick={addRow}><Icon icon={Plus} size={18} />Add item</button>
          <span className="spacer" />
          <button type="button" className="ghost" onClick={discard}>Discard</button>
          <button type="submit" className="primary" disabled={busy}>{busy ? "Saving…" : "Save tasks"}</button>
        </div>
      </form>
    );
  }

  return (
    <form onSubmit={read}>
      <header className="page">
        <p className="eyebrow">Step 1 of 2</p>
        <h1>Drop in your <span className="wordmark">messy notes</span></h1>
        <p className="muted">Cognify finds the actions, owners and dates. You check them before anything is saved.</p>
      </header>
      {done && <p role="status" className="banner good"><span>{done} <a href="#/today">See today</a></span></p>}
      <div className="card stack">
      <label className="date">
        Written on
        <input type="date" value={writtenOn} required disabled={waiting !== undefined} onChange={(e) => setWrittenOn(e.target.value)} />
      </label>
      <label>
        Meeting notes or a transcript
        <textarea rows={12} value={text} required disabled={waiting !== undefined} placeholder="e.g. Stand-up: I’ll send the client summary by Friday. Lerato will book the room…" onChange={(e) => setText(e.target.value)} />
      </label>
      <p className="muted small">
        Your note is sent to Google’s AI model to be read. On the free tier Google may use it to improve its products.
      </p>
      {waiting !== undefined && (
        <p role="status" className="banner">Reading your note. You can use other screens; come back here to check it.</p>
      )}
      {error && <p role="alert" className="notice">{error}</p>}
      <button type="submit" className="primary" disabled={busy || waiting !== undefined}>
        <Sparkles size={18} aria-hidden="true" />
        {busy || waiting !== undefined ? "Reading your note…" : "Read my note"}
      </button>
      </div>
    </form>
  );
}
