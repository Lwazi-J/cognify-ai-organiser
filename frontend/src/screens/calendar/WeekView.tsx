import type { Booking } from "../../api";
import { today } from "../../lib/dates";
import { addDays, clock, dayOf, isOn } from "./dates";

const HOUR_PX = 52;
const minutes = (time: string) => Number(time.slice(0, 2)) * 60 + Number(time.slice(3, 5));

type Placed = { entry: Booking; start: number; end: number; lane: number; lanes: number };

/** One day's entries, with those that overlap put side by side. */
function place(entries: Booking[], day: string): Placed[] {
  const timed = entries
    .filter((entry) => !entry.all_day && isOn(entry, day))
    .map((entry) => ({
      entry,
      start: entry.starts_at.slice(0, 10) < day ? 0 : minutes(clock(entry.starts_at)),
      end: entry.ends_at.slice(0, 10) > day ? 24 * 60 : minutes(clock(entry.ends_at)),
      lane: 0,
      lanes: 1,
    }))
    .sort((a, b) => a.start - b.start);
  let group: Placed[] = [], until = 0;
  const close = () => {
    const lanes = Math.max(...group.map((item) => item.lane)) + 1;
    group.forEach((item) => { item.lanes = lanes; });
  };
  for (const item of timed) {
    if (group.length && item.start >= until) {
      close();
      group = [];
    }
    // The first lane whose last entry has finished.
    while (group.some((other) => other.lane === item.lane && other.end > item.start)) item.lane += 1;
    group.push(item);
    until = Math.max(until, item.end);
  }
  if (group.length) close();
  return timed;
}

/** A week as a timetable: days across, hours down. */
export default function WeekView({ from, entries }: { from: string; entries: Booking[] }) {
  // Monday to Friday, with the weekend only when something is on it.
  const week = Array.from({ length: 7 }, (_, index) => addDays(from, index));
  const weekend = week.slice(5).some((day) => entries.some((entry) => isOn(entry, day)));
  const days = weekend ? week : week.slice(0, 5);
  const placed = days.map((day) => place(entries, day));
  // School hours, widened if something starts earlier or ends later.
  const first = Math.min(8, ...placed.flat().map((item) => Math.floor(item.start / 60)));
  const last = Math.max(18, ...placed.flat().map((item) => Math.ceil(item.end / 60)));
  const height = (last - first) * HOUR_PX;
  const top = (value: number) => ((value - first * 60) / 60) * HOUR_PX;

  return (
    <div className="timetable-scroll" tabIndex={0} role="region" aria-label="Timetable">
      <div className="timetable" style={{ gridTemplateColumns: `46px repeat(${days.length}, minmax(0, 1fr))` }}>
        <span />
        {days.map((day) => (
          <strong key={day} className={day === today() ? "timetable-head now" : "timetable-head"}>{dayOf(day)}</strong>
        ))}
        <div className="timetable-hours" style={{ height }}>
          {Array.from({ length: last - first }, (_, index) => (
            <span key={index} style={{ top: index * HOUR_PX }}>{String(first + index).padStart(2, "0")}:00</span>
          ))}
        </div>
        {placed.map((items, column) => (
          <div key={days[column]} className="timetable-day" style={{ height, backgroundSize: `100% ${HOUR_PX}px` }}>
            {items.map((item, index) => (
              <div key={index} className={`booking ${item.entry.kind}`}
                style={{
                  top: top(item.start), height: top(item.end) - top(item.start),
                  left: `${(item.lane / item.lanes) * 100}%`, width: `${100 / item.lanes}%`,
                }}
                title={`${item.entry.title} ${clock(item.entry.starts_at)}–${clock(item.entry.ends_at)}`}>
                <strong>{item.entry.title}</strong>
                <time>{clock(item.entry.starts_at)}–{clock(item.entry.ends_at)}</time>
              </div>
            ))}
          </div>
        ))}
      </div>
    </div>
  );
}
