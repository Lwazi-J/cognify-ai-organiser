import { ChevronLeft, ChevronRight } from "lucide-react";
import { useEffect, useState } from "react";
import { getBookings, type Booking, type CalendarState, type ImportKind } from "../../api";
import { today } from "../../lib/dates";
import { addDays, addMonths, dayOf, monday, monthDays, parse, when } from "./dates";
import MonthView from "./MonthView";
import WeekView from "./WeekView";

/** What is booked, drawn to suit the tab: everything by month, classes by week, exams by month. */
export default function Bookings({ kind, state }: { kind: ImportKind; state: CalendarState }) {
  // Each tab remembers where it was. Until moved, a timetable opens at its next entry.
  const [moved, setMoved] = useState<Partial<Record<ImportKind, string>>>({});
  const [selected, setSelected] = useState<string>();
  const [entries, setEntries] = useState<Booking[]>([]);
  const [error, setError] = useState("");

  const byWeek = kind === "class";
  const anchor = moved[kind] ?? (kind === "calendar" ? null : state.next[kind]) ?? today();
  const from = byWeek ? monday(anchor) : monthDays(anchor)[0];
  const to = byWeek ? addDays(from, 6) : monthDays(anchor).slice(-1)[0];

  // `state` changes after an import, a removal or a refresh, so the grid is read again.
  useEffect(() => {
    let current = true;
    getBookings(from, to)
      .then((found) => {
        if (!current) return;
        setEntries(found);
        setError("");
      })
      .catch((failure: Error) => current && setError(failure.message));
    return () => { current = false; };
  }, [from, to, state]);

  const go = (day: string) => {
    setMoved((current) => ({ ...current, [kind]: day }));
    setSelected(undefined);
  };
  const step = (by: number) => go(byWeek ? addDays(from, 7 * by) : addMonths(anchor, by));
  const period = byWeek ? "week" : "month";
  const shown = kind === "calendar" ? entries : entries.filter((entry) => entry.kind === kind);
  const day = selected ?? (kind === "calendar" && today().slice(0, 7) === anchor.slice(0, 7) ? today() : undefined);
  const listed = kind === "exam"
    ? shown.filter((entry) => entry.starts_at.slice(0, 7) === anchor.slice(0, 7))
    : shown.filter((entry) => day && entry.starts_at.slice(0, 10) <= day && day <= entry.ends_at.slice(0, 10));

  return (
    <section className="card stack bookings">
      <div className="actions">
        <h2>
          {byWeek
            ? `${dayOf(from)} to ${dayOf(to)}`
            : parse(anchor).toLocaleDateString(undefined, { month: "long", year: "numeric" })}
        </h2>
        <span className="spacer" />
        <button type="button" className="ghost" aria-label={`Previous ${period}`} onClick={() => step(-1)}>
          <ChevronLeft size={18} aria-hidden="true" />
        </button>
        <button type="button" className="ghost" onClick={() => go(today())}>Today</button>
        <button type="button" className="ghost" aria-label={`Next ${period}`} onClick={() => step(1)}>
          <ChevronRight size={18} aria-hidden="true" />
        </button>
      </div>

      {error && <p role="alert" className="notice">{error}</p>}
      {byWeek
        ? <WeekView from={from} entries={shown} />
        : <MonthView month={anchor} entries={shown} selected={day} onSelect={setSelected} />}

      {kind === "calendar" && (
        <p className="legend muted small">
          <span className="event">Event</span><span className="class">Class</span><span className="exam">Exam</span>
        </p>
      )}
      {byWeek && shown.length === 0 && <p className="muted">No classes this week.</p>}
      {kind === "exam" && listed.length === 0 && <p className="muted">No exams this month.</p>}
      {kind === "calendar" && day && listed.length === 0 && <p className="muted">Nothing booked on {dayOf(day)}.</p>}
      {!byWeek && listed.length > 0 && (
        <ul className="agenda">
          {listed.map((entry, index) => (
            <li key={index} className={`card ${entry.kind}`}>
              <time>{when(entry)}</time>
              <strong>{entry.title}</strong>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
