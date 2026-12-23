import { ChevronLeft, ChevronRight, TriangleAlert } from "lucide-react";
import { useEffect, useState } from "react";
import { getWeek, type Block, type Week as WeekPlan } from "../../api";
import Timetable, { type Column } from "../../components/Timetable";
import { clock, dayOf, minutesFrom } from "../../lib/dates";

const colour = (block: Block) => (block.kind === "task" ? (block.category ?? "study") : "booked");

const TYPES = { task: "Task", work: "Work", event: "Event", class: "Class", exam: "Exam" };
const typeOf = (block: Block) =>
  block.kind === "task" ? (block.category === "work" ? "Work task" : "Study task") : TYPES[block.kind];

function column(day: WeekPlan["days"][number]): Column {
  const at = (block: Block) => ({ start: minutesFrom(day.date, block.start), end: minutesFrom(day.date, block.end) });
  const above = [
    ...day.all_day.map((title) => <span key={`all ${title}`}>All day: {title}</span>),
    ...day.done.map((title, index) => <span key={`done ${index}`} className="done">Done: {title}</span>),
  ];
  return {
    day: day.date,
    name: dayOf(day.date),
    past: day.past,
    // Working hours lie behind the work tasks placed in them.
    shaded: day.blocks.filter((block) => block.kind === "work").map(at),
    items: day.blocks.filter((block) => block.kind !== "work").map((block) => ({
      ...at(block), title: block.title, time: `${clock(block.start)}–${clock(block.end)}`, kind: colour(block),
      details: {
        title: block.title,
        lines: [`${dayOf(block.start)}, ${clock(block.start)}–${clock(block.end)}`, typeOf(block)],
      },
    })),
    above: above.length ? above : undefined,
    below: day.past ? undefined : (
      <>
        <span>{day.free_hours} h free</span>
        {day.bed && <span>bed {clock(day.bed)}</span>}
      </>
    ),
  };
}

// The same limits the server accepts.
const EARLIEST = -52, LATEST = 8;

function label(offset: number): string {
  if (offset === 0) return "This week";
  if (offset === 1) return "Next week";
  if (offset === -1) return "Last week";
  return offset > 0 ? `In ${offset} weeks` : `${-offset} weeks ago`;
}

export default function Week() {
  const [offset, setOffset] = useState(0);
  const [week, setWeek] = useState<WeekPlan>();
  const [error, setError] = useState("");

  useEffect(() => {
    // A slow reply for a week already left must not replace the one now chosen.
    let current = true;
    setWeek(undefined);
    setError("");
    getWeek(offset)
      .then((found) => current && setWeek(found))
      .catch((failure: Error) => current && setError(failure.message));
    return () => { current = false; };
  }, [offset]);

  return (
    <>
      <header className="page">
        <p className="eyebrow">{label(offset)}</p>
        <h1>{week ? `Week of ${dayOf(week.days[0].date)}` : "Your week"}</h1>
      </header>

      <div className="actions">
        <button type="button" className="ghost" aria-label="Previous week" disabled={offset <= EARLIEST}
          onClick={() => setOffset(offset - 1)}>
          <ChevronLeft size={18} aria-hidden="true" />
        </button>
        <button type="button" className="ghost" aria-label="Next week" disabled={offset >= LATEST}
          onClick={() => setOffset(offset + 1)}>
          <ChevronRight size={18} aria-hidden="true" />
        </button>
        {offset !== 0 && (
          <button type="button" className="ghost" onClick={() => setOffset(0)}>This week</button>
        )}
      </div>
      {offset < 0 && <p className="muted small">A past week shows your bookings and the tasks you finished.</p>}

      {error && <p role="alert" className="notice">{error} <a href="#/today">Go to Today</a></p>}
      {!week && !error && <p role="status">Planning your week…</p>}

      {week && week.unplaced.length > 0 && (
        <p className="banner">
          <TriangleAlert size={20} aria-hidden="true" />
          <span>
            Does not fit {offset === 0 ? "this week" : "that week"}: {week.unplaced.map((task) => `${task.title} (${task.hours_left_over} h short)`).join(", ")}.{" "}
            <a href="#/tasks">Change</a>
          </span>
        </p>
      )}

      {week && (
        <section className="card stack">
          <Timetable columns={week.days.map(column)} />
          <p className="legend muted small">
            <span className="study">Study task</span><span className="work">Work task</span>
            <span className="booked">Booked</span><span className="hours">Work hours</span>
          </p>
        </section>
      )}
    </>
  );
}
