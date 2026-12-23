import type { Booking } from "../../api";
import Timetable from "../../components/Timetable";
import { minutesFrom } from "../../lib/dates";
import { addDays, clock, dayOf, detailsOf, isOn } from "./dates";

const DAY = 24 * 60;

/** A week of classes as a timetable. */
export default function WeekView({ from, entries }: { from: string; entries: Booking[] }) {
  // Monday to Friday, with the weekend only when something is on it.
  const week = Array.from({ length: 7 }, (_, index) => addDays(from, index));
  const weekend = week.slice(5).some((day) => entries.some((entry) => isOn(entry, day)));
  const columns = (weekend ? week : week.slice(0, 5)).map((day) => ({
    day,
    name: dayOf(day),
    items: entries
      .filter((entry) => !entry.all_day && isOn(entry, day))
      .map((entry) => ({
        title: entry.title,
        time: `${clock(entry.starts_at)}–${clock(entry.ends_at)}`,
        kind: entry.kind,
        details: detailsOf(entry),
        start: Math.max(0, minutesFrom(day, entry.starts_at)),
        end: Math.min(DAY, minutesFrom(day, entry.ends_at)),
      })),
  }));
  return <Timetable columns={columns} />;
}
