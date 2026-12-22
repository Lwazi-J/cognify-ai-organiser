import { TriangleAlert } from "lucide-react";
import { useEffect, useState } from "react";
import { getWeek, today, type Block, type Week as WeekPlan } from "../api";

const clock = (value: string) => value.slice(11, 16);
const colour = (block: Block) => (block.kind === "task" ? (block.category ?? "study") : block.kind === "work" ? "work" : "");
const dayName = (value: string) =>
  new Date(value + "T00:00").toLocaleDateString(undefined, { weekday: "short", day: "numeric", month: "short" });

export default function Week() {
  const [week, setWeek] = useState<WeekPlan>();
  const [error, setError] = useState("");

  useEffect(() => {
    getWeek().then(setWeek).catch((failure: Error) => setError(failure.message));
  }, []);

  return (
    <>
      <header className="page">
        <p className="eyebrow">This week</p>
        <h1>{week ? `Week of ${dayName(week.days[0].date)}` : "Your week"}</h1>
      </header>

      {error && <p role="alert" className="notice">{error} <a href="#/today">Go to Today</a></p>}
      {!week && !error && <p role="status">Planning your week…</p>}

      {week && week.unplaced.length > 0 && (
        <p className="banner">
          <TriangleAlert size={20} aria-hidden="true" />
          <span>
            Does not fit this week: {week.unplaced.map((task) => `${task.title} (${task.hours_left_over} h short)`).join(", ")}.{" "}
            <a href="#/tasks">Change</a>
          </span>
        </p>
      )}

      <div className="week">
        {week?.days.map((day) => (
          <article key={day.date} className={`card${day.past ? " past" : ""}${day.date === today() ? " now" : ""}`}>
            <h2>{dayName(day.date)}</h2>
            {day.all_day.map((title) => <p key={title} className="muted small">All day: {title}</p>)}
            {day.blocks.length === 0 && <p className="muted small">Nothing planned</p>}
            <ul>
              {day.blocks.map((block, index) => (
                <li key={index} className={colour(block)}>
                  <time>{clock(block.start)}–{clock(block.end)}</time>
                  {block.title}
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
