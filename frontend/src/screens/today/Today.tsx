import { Check, Moon, NotebookPen, Sparkles, TriangleAlert } from "lucide-react";
import { useEffect, useState } from "react";
import { changeTask, getCalendar, getPlan, getProfile, refreshCalendar, type Plan, type PlanTask, type Block, type User } from "../../api";
import { dayColumn } from "../../components/dayColumn";
import Icon from "../../components/Icon";
import ProfileForm from "../../components/ProfileForm";
import Timetable from "../../components/Timetable";

// The server sends local times, so the text can be cut without converting.
const clock = (value: string) => value.slice(11, 16);
const minutes = (block: Block) => (Date.parse(block.end) - Date.parse(block.start)) / 60_000;
const colour = (block: Block) => (block.kind === "task" ? (block.category ?? "study") : "fixed");

function greeting(now: string): string {
  const hour = Number(now.slice(11, 13));
  if (hour < 4) return "Still up";
  if (hour < 12) return "Good morning";
  return hour < 18 ? "Good afternoon" : "Good evening";
}

function hours(value: number): string {
  return `${Number(value.toFixed(1))} h`;
}

function Bedtime({ plan }: { plan: Plan }) {
  return (
    <div className="bedtime">
      <Icon icon={Moon} size={34} />
      <p className="label">{plan.night_shift ? "Sleep once you are home" : "Bed by"}</p>
      <p className="big">{clock(plan.bed)}</p>
      {plan.bed_passed ? (
        <p className="notice">Past bedtime. {hours(plan.sleep_possible_hours)} of sleep still possible.</p>
      ) : (
        <p className="muted">
          Up at {clock(plan.wake)}
          {plan.first_commitment && ` · ${plan.first_commitment.title} ${clock(plan.first_commitment.at)}`}
          {plan.default_wake && " (default, nothing booked)"}
        </p>
      )}
      <p className="stat">
        <span><strong>{hours(plan.free_hours)}</strong> own time</span>
        {plan.work_hours > 0 && <span><strong>{hours(plan.work_hours)}</strong> work time</span>}
      </p>
    </div>
  );
}

export default function Today({ user }: { user: User }) {
  const [plan, setPlan] = useState<Plan>();
  const [needsProfile, setNeedsProfile] = useState(false);
  const [error, setError] = useState("");

  async function load() {
    try {
      if (!(await getProfile())) return setNeedsProfile(true);
      setNeedsProfile(false);
      setPlan(await getPlan());
      // Read Google Calendar again if the last read is over 15 minutes old, then replan.
      const calendar = await getCalendar();
      const age = calendar.last_read_at ? Date.now() - Date.parse(calendar.last_read_at) : Infinity;
      if (calendar.connected && age > 15 * 60_000) {
        await refreshCalendar();
        setPlan(await getPlan());
      }
    } catch (failure) {
      setError((failure as Error).message);
    }
  }

  useEffect(() => { load(); }, []);

  async function done(task: PlanTask) {
    setError("");
    try {
      await changeTask(task.id, { status: "done" });
      await load();
    } catch (failure) {
      setError((failure as Error).message);
    }
  }

  const name = user.name.split(" ")[0];

  if (needsProfile) {
    return (
      <>
        <header className="page">
          <p className="eyebrow">Welcome, {name}</p>
          <h1>How do you spend your week?</h1>
          <p className="muted">Cognify uses this to fit tasks around your day and protect your sleep.</p>
        </header>
        <ProfileForm onSaved={load} />
      </>
    );
  }
  if (!plan) {
    return error ? <p role="alert" className="notice">{error}</p> : <p role="status">Planning your day…</p>;
  }

  const startOf = (task: PlanTask) => plan.blocks.find((block) => block.task_id === task.id)?.start;
  // "Do this first" is what can be started soonest; the queue keeps the ranked order.
  const soonest = plan.blocks.find((block) => block.kind === "task")?.task_id;
  const first = plan.tasks.find((task) => task.id === soonest) ?? plan.tasks[0];
  const rest = plan.tasks.filter((task) => task !== first);
  const squeezed = plan.tasks.filter((task) => !task.fits && !task.waits_for_work && task.band <= 2);
  const waiting = plan.tasks.filter((task) => task.waits_for_work && task.band <= 2);
  const date = new Date(plan.now).toLocaleDateString(undefined, { weekday: "long", day: "numeric", month: "long" });

  return (
    <>
      <header className="page split">
        <div>
          <p className="eyebrow">{date}</p>
          <h1>{greeting(plan.now)}, <span className="wordmark">{name}</span></h1>
        </div>
        <a className="primary" href="#/add"><NotebookPen size={18} aria-hidden="true" />Add a note</a>
      </header>

      {error && <p role="alert" className="notice">{error}</p>}

      <section className="hero">
        <div className="focus">
          {first ? (
            <>
              <p className="label"><Sparkles size={16} aria-hidden="true" /> Do this first</p>
              <h2>{first.title}</h2>
              <p className="reason">{first.reason}</p>
              <p className="meta">
                <span className={`chip ${first.category}`}>{first.category}</span>
                <span>{first.estimate_assumed ? "1 h assumed" : hours(first.estimate_hours!)}</span>
                {startOf(first) && <span>starts {clock(startOf(first)!)}</span>}
                {first.note_title && <span>from “{first.note_title}”</span>}
              </p>
              <button type="button" className="primary" onClick={() => done(first)}>
                <Check size={18} aria-hidden="true" />Mark done
              </button>
            </>
          ) : (
            <>
              <h2>Nothing is waiting</h2>
              <p className="muted">Add a note or a task and Cognify will tell you where to start.</p>
              <a className="ghost" href="#/tasks">Add a task</a>
            </>
          )}
        </div>
        <Bedtime plan={plan} />
      </section>

      {plan.all_day.length > 0 && (
        <div className="all-day">
          {plan.all_day.map((title) => <span key={title}>All day: {title}</span>)}
        </div>
      )}

      {plan.blocks.length > 0 && (
        <div className="strip" aria-hidden="true">
          {plan.blocks.map((block, index) => (
            <span key={index} className={colour(block)} style={{ flexGrow: minutes(block) }}
              title={`${clock(block.start)} ${block.title}`} />
          ))}
        </div>
      )}

      {plan.clashes.length > 0 && (
        <p role="alert" className="banner">
          <TriangleAlert size={20} aria-hidden="true" />
          <span>Falls inside your sleep time: {plan.clashes.join(", ")}</span>
        </p>
      )}
      {squeezed.length > 0 && (
        <p className="banner">
          <TriangleAlert size={20} aria-hidden="true" />
          <span>Does not fit before bed: {squeezed.map((task) => task.title).join(", ")}. <a href="#/tasks">Change</a></span>
        </p>
      )}

      {waiting.length > 0 && (
        <p className="banner">
          <TriangleAlert size={20} aria-hidden="true" />
          <span>No work time left before bed, so these wait: {waiting.map((task) => task.title).join(", ")}.</span>
        </p>
      )}

      <div className="columns">
        <section>
          <h3>Then</h3>
          {rest.length === 0 && <p className="muted">Nothing else in the queue.</p>}
          <ol className="queue">
            {rest.map((task, index) => (
              <li key={task.id} className={`card ${task.category}`}>
                <span className="rank" aria-hidden="true">{index + 2}</span>
                <button type="button" className="round" aria-label={`Done: ${task.title}`} onClick={() => done(task)}>
                  <Check size={18} aria-hidden="true" />
                </button>
                <strong>{task.title}</strong>
                <p className="muted small">
                  {task.reason} · {task.estimate_assumed ? "1 h assumed" : hours(task.estimate_hours!)}
                  {task.waits_for_work ? " · in work hours" : !task.fits && " · not today"}
                </p>
                <span className={`chip ${task.category}`}>{task.category}</span>
              </li>
            ))}
          </ol>
        </section>
        <section>
          <h3>Your time</h3>
          {plan.blocks.length === 0 ? <p className="muted">Nothing is scheduled before bed.</p> : (
            <div className="card day-grid">
              {/* Only the time still left is planned, so the grid starts at the current hour. */}
              <Timetable from={Number(plan.now.slice(11, 13))} columns={[{
                ...dayColumn(plan.now.slice(0, 10), plan.blocks),
                name: "Today",
                below: <span>Sleep {clock(plan.bed)}</span>,
              }]} />
            </div>
          )}
        </section>
      </div>
    </>
  );
}
