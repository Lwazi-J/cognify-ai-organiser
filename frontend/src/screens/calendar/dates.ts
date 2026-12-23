import type { Booking, CalendarEntry } from "../../api";
import { dayOf, parse } from "../../lib/dates";

export { clock, dayOf, parse } from "../../lib/dates";

export function iso(date: Date): string {
  const two = (value: number) => String(value).padStart(2, "0");
  return `${date.getFullYear()}-${two(date.getMonth() + 1)}-${two(date.getDate())}`;
}

export function addDays(day: string, count: number): string {
  const date = parse(day);
  date.setDate(date.getDate() + count);
  return iso(date);
}

export const monday = (day: string) => addDays(day, -((parse(day).getDay() + 6) % 7));

export function addMonths(day: string, count: number): string {
  const date = parse(day);
  return iso(new Date(date.getFullYear(), date.getMonth() + count, 1));
}

/** The whole weeks, Monday first, that show the month `day` falls in. */
export function monthDays(day: string): string[] {
  const first = day.slice(0, 8) + "01";
  const start = monday(first);
  const last = addDays(addMonths(first, 1), -1);
  const count = Math.round((parse(monday(last)).getTime() - parse(start).getTime()) / 86_400_000) + 7;
  return Array.from({ length: count }, (_, index) => addDays(start, index));
}

/** Whether the entry is on that day. One ending at midnight does not reach into it. */
export function isOn(entry: CalendarEntry, day: string): boolean {
  const start = entry.starts_at.slice(0, 10), end = entry.ends_at;
  const last = end.slice(11, 16) === "00:00" && end.slice(0, 10) > start ? addDays(end, -1) : end.slice(0, 10);
  return start <= day && day <= last;
}

// Times from the server are already in the user's zone; a preview of a file is in UTC.
export function when(entry: CalendarEntry): string {
  if (entry.all_day) return `${dayOf(entry.starts_at)}, all day`;
  const start = new Date(entry.starts_at), end = new Date(entry.ends_at);
  const time = (value: Date) => value.toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" });
  return `${dayOf(iso(start))}, ${time(start)}–${time(end)}`;
}

const KINDS = { event: "Event", class: "Class", exam: "Exam" };

/** What the details card says about a booking. */
export const detailsOf = (entry: Booking) => ({
  title: entry.title,
  lines: [when(entry), KINDS[entry.kind], ...(entry.group_name ? [`Module: ${entry.group_name}`] : [])],
});
