import { useEffect, useRef, type ReactNode } from "react";
import { today } from "../lib/dates";
import { useDetails, type Details } from "./useDetails";

const HOUR_PX = 60;
const SHORTEST_PX = 15;
/** Below this height there is room for one line only. */
const ONE_LINE_PX = 50;

/** Something at a time of day. `start` and `end` are minutes from the start of its column's day. */
export type Item = { title: string; time: string; kind: string; start: number; end: number; details: Details };
export type Column = {
  day: string;
  name: string;
  items: Item[];
  /** Times shaded behind the items, such as working hours. */
  shaded?: { start: number; end: number }[];
  above?: ReactNode;
  below?: ReactNode;
  past?: boolean;
};

type Placed = Item & { lane: number; lanes: number };

/** Puts items that overlap side by side. */
function place(items: Item[]): Placed[] {
  const placed = items.map((item) => ({ ...item, lane: 0, lanes: 1 })).sort((a, b) => a.start - b.start);
  let group: Placed[] = [], until = 0;
  const close = () => {
    const lanes = Math.max(...group.map((item) => item.lane)) + 1;
    group.forEach((item) => { item.lanes = lanes; });
  };
  for (const item of placed) {
    if (group.length && item.start >= until) {
      close();
      group = [];
      until = 0;
    }
    // The first lane whose last item has finished.
    while (group.some((other) => other.lane === item.lane && other.end > item.start)) item.lane += 1;
    group.push(item);
    until = Math.max(until, item.end);
  }
  if (group.length) close();
  return placed;
}

/** Days across, hours down. It keeps its width and scrolls inside its own box on a narrow screen. */
export default function Timetable({ columns, from }: { columns: Column[]; from?: number }) {
  const times = columns.flatMap((column) => [...column.items, ...(column.shaded ?? [])]);
  // School hours, widened if something starts earlier or ends later. With `from`, the grid starts
  // at that hour and what came before it is cut off.
  const first = from ?? Math.min(8, ...times.map((time) => Math.floor(time.start / 60)));
  const last = Math.max(from === undefined ? 18 : from + 1, ...times.map((time) => Math.ceil(time.end / 60)));
  const height = (last - first) * HOUR_PX;
  const top = (value: number) => (Math.max(0, value - first * 60) / 60) * HOUR_PX;
  const template = { gridTemplateColumns: `46px repeat(${columns.length}, minmax(0, 1fr))` };
  const state = (column: Column) => (column.day === today() ? " now" : column.past ? " past" : "");

  const { about, card } = useDetails();

  // On a narrow screen, start at today rather than at Monday.
  const box = useRef<HTMLDivElement>(null);
  const firstDay = columns[0]?.day;
  useEffect(() => {
    const now = box.current?.querySelector<HTMLElement>(".timetable-day.now");
    if (box.current) box.current.scrollLeft = now ? now.offsetLeft - 50 : 0;
  }, [firstDay]);

  return (
    <div ref={box} className="timetable-scroll" tabIndex={0} role="region" aria-label="Timetable">
      <div className={columns.length === 1 ? "timetable single" : "timetable"} style={template}>
        <span />
        {columns.map((column) => (
          <strong key={column.day} className={`timetable-head${state(column)}`}>{column.name}</strong>
        ))}
        {columns.some((column) => column.above) && (
          <>
            <span />
            {columns.map((column) => <div key={column.day} className="timetable-note">{column.above}</div>)}
          </>
        )}
        <div className="timetable-hours" style={{ height }}>
          {Array.from({ length: last - first }, (_, index) => (
            <span key={index} style={{ top: index * HOUR_PX }}>{String((first + index) % 24).padStart(2, "0")}:00</span>
          ))}
        </div>
        {columns.map((column) => (
          <div key={column.day} className={`timetable-day${state(column)}`}
            style={{ height, backgroundSize: `100% ${HOUR_PX}px` }}>
            {column.shaded?.filter((band) => band.end > first * 60).map((band, index) => (
              <div key={`band ${index}`} className="shaded"
                style={{ top: top(band.start), height: top(band.end) - top(band.start) }} />
            ))}
            {place(column.items).map((item, index) => {
              const size = Math.max(SHORTEST_PX, top(item.end) - top(item.start));
              return (
                <button key={index} type="button" {...about(item.details)}
                  className={`booking ${item.kind}${size < ONE_LINE_PX ? " one-line" : ""}`}
                  style={{
                    top: top(item.start), height: size,
                    left: `${(item.lane / item.lanes) * 100}%`, width: `${100 / item.lanes}%`,
                  }}>
                  <strong>{item.title}</strong>
                  <time>{item.time}</time>
                </button>
              );
            })}
          </div>
        ))}
        {columns.some((column) => column.below) && (
          <>
            <span />
            {columns.map((column) => <div key={column.day} className="timetable-note">{column.below}</div>)}
          </>
        )}
      </div>
      {card}
    </div>
  );
}
