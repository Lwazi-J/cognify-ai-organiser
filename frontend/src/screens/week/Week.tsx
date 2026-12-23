import { ChevronLeft, ChevronRight, TriangleAlert } from "lucide-react";
import { useEffect, useState } from "react";
import { getWeek, type Block, type Week as WeekPlan } from "../../api";
import { today } from "../../lib/dates";

const clock = (value: string) => value.slice(11, 16);
const colour = (block: Block) => (block.kind === "task" ? (block.category ?? "study") : block.kind === "work" ? "work" : "");
const dayName = (value: string) =>
  new Date(value + "T00:00").toLocaleDateString(undefined, { weekday: "short", day: "numeric", month: "short" });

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
        <h1>{week ? `Week of ${dayName(week.days[0].date)}` : "Your week"}</h1>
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

      <div className="week">
        {week?.days.map((day) => (
          <article key={day.date} className={`card${day.past ? " past" : ""}${day.date === today() ? " now" : ""}`}>
            <h2>{dayName(day.date)}</h2>
            {day.all_day.map((title) => <p key={title} className="muted small">All day: {title}</p>)}
            {day.blocks.length + day.done.length === 0 && <p className="muted small">Nothing planned</p>}
            <ul>
              {day.blocks.map((block, index) => (
                <li key={index} className={colour(block)}>
                  <time>{clock(block.start)}–{clock(block.end)}</time>
                  {block.title}
                </li>
              ))}
              {day.done.map((title, index) => (
                <li key={`done ${index}`} className="done">
                  <time>Done</time>
                  {title}
                </li>
              ))}
            </ul>
            {!day.past && (
              <p className="muted small foot">
                {day.free_hours} h free{day.bed && ` · bed ${clock(day.bed)}`}
              </p>
            )}
          </article>
        ))}
      </div>
    </>
  );
}
