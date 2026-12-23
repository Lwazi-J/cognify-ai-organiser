import { RefreshCw, Trash2, TriangleAlert, Upload } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import {
  confirmImport, getCalendar, readImport, refreshCalendar, removeImport,
  type CalendarEntry, type CalendarState, type ImportKind, type Preview, type SavedImport, type TimetableEntry,
} from "../../api";

const KINDS: { value: ImportKind; label: string }[] = [
  { value: "calendar", label: "Calendar file" },
  { value: "class", label: "Class timetable" },
  { value: "exam", label: "Exam timetable" },
];
const WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

const dayOf = (value: string) =>
  new Date(value.slice(0, 10) + "T00:00").toLocaleDateString(undefined, {
    weekday: "short", day: "numeric", month: "short",
  });

// Times from the server are already in the user's zone; a preview of a file is in UTC.
function when(entry: CalendarEntry): string {
  if (entry.all_day) return `${dayOf(entry.starts_at)}, all day`;
  const start = new Date(entry.starts_at), end = new Date(entry.ends_at);
  const clock = (value: Date) => value.toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" });
  return `${start.toLocaleDateString(undefined, { weekday: "short", day: "numeric", month: "short" })}, ${clock(start)}–${clock(end)}`;
}

const incomplete = (entry: TimetableEntry) =>
  !(entry.date || entry.weekday) || !entry.start || !entry.end;

export default function Calendar() {
  const [state, setState] = useState<CalendarState>();
  const [kind, setKind] = useState<ImportKind>("calendar");
  const [file, setFile] = useState<File>();
  const [text, setText] = useState("");
  const [preview, setPreview] = useState<Preview>();
  const [kept, setKept] = useState<boolean[]>([]);
  const [rows, setRows] = useState<TimetableEntry[]>([]);
  const [until, setUntil] = useState("");
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const [done, setDone] = useState("");

  const load = () => getCalendar().then(setState).catch((failure: Error) => setError(failure.message));
  useEffect(() => { load(); }, []);

  async function run(label: string, work: () => Promise<void>) {
    setBusy(label);
    setError("");
    setDone("");
    try {
      await work();
    } catch (failure) {
      setError((failure as Error).message);
      await load();
    } finally {
      setBusy("");
    }
  }

  const refresh = () => run("refresh", async () => setState(await refreshCalendar()));

  function upload(event: FormEvent) {
    event.preventDefault();
    run("read", async () => {
      const result = await readImport(kind, file, text);
      setPreview(result);
      setKept(result.entries.map((entry) => result.type === "calendar" || !incomplete(entry as TimetableEntry)));
      if (result.type !== "calendar") setRows(result.entries);
    });
  }

  function save(event: FormEvent) {
    event.preventDefault();
    if (!preview) return;
    run("save", async () => {
      const chosen = kept.flatMap((keep, index) => (keep ? [index] : []));
      const result = await confirmImport(
        preview.id,
        preview.type === "calendar"
          ? { keep: chosen }
          : { entries: chosen.map((index) => rows[index]), repeat_until: until || null },
      );
      setPreview(undefined);
      setFile(undefined);
      setText("");
      setDone(
        `Added ${result.added} to your calendar` +
          (result.tasks ? ` and ${result.tasks} to your tasks.` : "."),
      );
      await load();
    });
  }

  function remove(item: SavedImport) {
    const extra = item.type === "exam" ? " and the study tasks made from them"
      : item.type === "earlier" ? " and any study tasks made from exams among them" : "";
    if (!window.confirm(`Remove ${item.count} imported ${item.count === 1 ? "entry" : "entries"}${extra}?`)) return;
    run("remove", async () => {
      await removeImport(item.id);
      setDone("Import removed.");
      await load();
    });
  }

  const set = (index: number, change: Partial<TimetableEntry>) =>
    setRows((current) => current.map((row, i) => (i === index ? { ...row, ...change } : row)));
  const keep = (index: number, value: boolean) =>
    setKept((current) => current.map((old, i) => (i === index ? value : old)));

  if (preview) {
    const count = kept.filter(Boolean).length;
    const weekly = preview.type !== "calendar" && rows.some((row, i) => kept[i] && !row.date);
    return (
      <form onSubmit={save}>
        <header className="page">
          <p className="eyebrow">Check before importing</p>
          <h1>Found {preview.entries.length} {preview.entries.length === 1 ? "entry" : "entries"}</h1>
        </header>

        {preview.type === "calendar"
          ? preview.entries.map((entry, index) => (
              <label key={index} className="card item check">
                <input type="checkbox" checked={kept[index]} onChange={(e) => keep(index, e.target.checked)} />
                <strong>{entry.title}</strong>
                <span className="muted">{when(entry)}</span>
              </label>
            ))
          : rows.map((row, index) => (
              <fieldset key={index} className={`card item${kept[index] ? "" : " skipped"}${incomplete(row) ? " flagged" : ""}`}>
                <label className="check">
                  <input type="checkbox" checked={kept[index]} onChange={(e) => keep(index, e.target.checked)} />
                  Keep
                </label>
                <label className="wide">What
                  <input required={kept[index]} maxLength={200} value={row.title} onChange={(e) => set(index, { title: e.target.value })} />
                </label>
                <label>Date
                  <input type="date" value={row.date} onChange={(e) => set(index, { date: e.target.value, weekday: "" })} />
                </label>
                {preview.type === "class" && (
                  <label>or every
                    <select value={row.weekday} onChange={(e) => set(index, { weekday: e.target.value, date: "" })}>
                      <option value="">not weekly</option>
                      {WEEKDAYS.map((day) => <option key={day} value={day.toLowerCase()}>{day}</option>)}
                    </select>
                  </label>
                )}
                <label>Starts
                  <input type="time" required={kept[index]} value={row.start} onChange={(e) => set(index, { start: e.target.value })} />
                </label>
                <label>Ends
                  <input type="time" required={kept[index]} value={row.end} onChange={(e) => set(index, { end: e.target.value })} />
                </label>
                <label>Module
                  <input maxLength={100} value={row.group_name} onChange={(e) => set(index, { group_name: e.target.value })} />
                </label>
                {incomplete(row) && <p className="notice wide">Something could not be read. Fill it in, or leave this entry out.</p>}
              </fieldset>
            ))}

        {weekly && (
          <label className="date">Classes repeat weekly until
            <input type="date" required value={until} onChange={(e) => setUntil(e.target.value)} />
          </label>
        )}
        {error && <p role="alert" className="notice">{error}</p>}
        <div className="actions">
          <span className="spacer" />
          <button type="button" className="ghost" onClick={() => setPreview(undefined)}>Cancel</button>
          <button type="submit" className="primary" disabled={!count || !!busy}>
            {busy ? "Importing…" : `Import ${count}`}
          </button>
        </div>
      </form>
    );
  }

  return (
    <>
      <header className="page">
        <p className="eyebrow">Calendar</p>
        <h1>What is already booked</h1>
      </header>

      {done && <p role="status" className="banner good">{done}</p>}
      {error && <p role="alert" className="notice">{error}</p>}

      <section className="card line">
        {!state ? (
          <p>Loading…</p>
        ) : state.connected ? (
          <>
            <p>
              Google Calendar, read only.{" "}
              <span className="muted">
                {state.last_read_at ? `Last read ${new Date(state.last_read_at).toLocaleString()}.` : "Not read yet."}
              </span>
            </p>
            <button type="button" className="ghost" onClick={refresh} disabled={!!busy}>
              <RefreshCw size={18} aria-hidden="true" />{busy === "refresh" ? "Reading…" : "Refresh"}
            </button>
          </>
        ) : (
          <>
            <p>Cognify cannot read your calendar.</p>
            <a className="ghost" href="/auth/login">Reconnect</a>
          </>
        )}
      </section>

      <form className="card stack" onSubmit={upload}>
        <div className="segmented" role="group" aria-label="What to add">
          {KINDS.map((option) => (
            <button key={option.value} type="button" aria-pressed={kind === option.value}
              onClick={() => { setKind(option.value); setFile(undefined); }}>
              {option.label}
            </button>
          ))}
        </div>
        <label>{kind === "calendar" ? "An .ics file" : "PDF, scan, photo (JPG, PNG), CSV or text file"}
          <input key={kind} type="file" accept={kind === "calendar" ? ".ics" : ".pdf,.png,.jpg,.jpeg,.csv,.txt"}
            required={kind === "calendar"} onChange={(e) => setFile(e.target.files?.[0])} />
        </label>
        {kind !== "calendar" && (
          <>
            <label>or paste the timetable
              <textarea rows={5} value={text} maxLength={20000} required={!file} onChange={(e) => setText(e.target.value)} />
            </label>
            <p className="muted small">
              The timetable is sent to Google’s AI model to be read. Leave out names and student numbers.
            </p>
          </>
        )}
        <div className="actions">
          <span className="spacer" />
          <button type="submit" className="primary" disabled={!!busy}>
            <Upload size={18} aria-hidden="true" />{busy === "read" ? "Reading…" : "Read it"}
          </button>
        </div>
      </form>

      {state?.imports.length ? (
        <>
          <h3>Imported</h3>
          <ul className="agenda">
            {state.imports.map((item) => (
              <li key={item.id} className="card imported">
                <div>
                  <strong>{KINDS.find((option) => option.value === item.type)?.label ?? "Earlier imports"}</strong>
                  <p className="muted small">
                    {item.count} {item.count === 1 ? "entry" : "entries"}, {dayOf(item.first)}
                    {dayOf(item.last) !== dayOf(item.first) && ` to ${dayOf(item.last)}`}
                    {": "}
                    {item.titles.slice(0, 3).join(", ")}{item.titles.length > 3 ? "…" : ""}
                  </p>
                </div>
                <button type="button" className="ghost" onClick={() => remove(item)} disabled={!!busy}>
                  <Trash2 size={18} aria-hidden="true" />Remove
                </button>
              </li>
            ))}
          </ul>
        </>
      ) : null}

      <h3>Coming up</h3>
      {state?.clashes.length ? (
        <p className="banner">
          <TriangleAlert size={20} aria-hidden="true" />
          <span>Overlaps: {state.clashes.join("; ")}</span>
        </p>
      ) : null}
      {state && state.upcoming.length === 0 && <p className="muted">Nothing booked yet.</p>}
      <ul className="agenda">
        {state?.upcoming.map((entry, index) => (
          <li key={index} className="card">
            <time>{when(entry)}</time>
            <strong>{entry.title}</strong>
          </li>
        ))}
      </ul>
    </>
  );
}
