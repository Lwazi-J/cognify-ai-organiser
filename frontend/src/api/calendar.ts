import { send } from "./client";

export type CalendarEntry = { title: string; starts_at: string; ends_at: string; all_day: boolean };
export type Booking = CalendarEntry & { kind: "event" | "class" | "exam"; group_name: string | null };
export type SavedImport = {
  id: number;
  type: ImportKind | "earlier"; // saved before imports were recorded
  count: number;
  titles: string[];
  first: string;
  last: string;
};
export type CalendarState = {
  connected: boolean;
  last_read_at: string | null;
  upcoming: CalendarEntry[];
  next: { class: string | null; exam: string | null };
  clashes: string[];
  imports: SavedImport[];
};
export type TimetableEntry = {
  title: string;
  date: string;
  weekday: string;
  start: string;
  end: string;
  group_name: string;
};
export type ImportKind = "calendar" | "class" | "exam";
export type Preview =
  | { id: number; type: "calendar"; entries: CalendarEntry[] }
  | { id: number; type: "class" | "exam"; entries: TimetableEntry[] };

export const getCalendar = () => send<CalendarState>("GET", "/v1/calendar");
export const getBookings = (from: string, to: string) =>
  send<Booking[]>("GET", `/v1/calendar/entries?from=${from}&to=${to}`);
export const refreshCalendar = () => send<CalendarState>("POST", "/v1/calendar/refresh");

export function readImport(kind: ImportKind, file: File | undefined, text: string) {
  const form = new FormData();
  if (file) form.append("file", file);
  if (kind === "calendar") return send<Preview>("POST", "/v1/imports/calendar", form);
  form.append("kind", kind);
  form.append("text", text);
  return send<Preview>("POST", "/v1/imports/timetable", form);
}

export const removeImport = (id: number) => send<void>("DELETE", `/v1/imports/${id}`);
export const confirmImport = (
  id: number,
  body: { keep?: number[]; entries?: TimetableEntry[]; repeat_until?: string | null },
) => send<{ added: number; tasks: number }>("POST", `/v1/imports/${id}/confirm`, body);
