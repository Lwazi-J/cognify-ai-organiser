/** Today's date as YYYY-MM-DD in the user's own time zone. */
export function today(): string {
  const now = new Date();
  return new Date(now.getTime() - now.getTimezoneOffset() * 60_000).toISOString().slice(0, 10);
}

// Days are written YYYY-MM-DD and read as the user's own, never converted between zones.
export const parse = (day: string) => new Date(day.slice(0, 10) + "T00:00");

export const clock = (value: string) => value.slice(11, 16);

export const dayOf = (value: string) =>
  parse(value).toLocaleDateString(undefined, { weekday: "short", day: "numeric", month: "short" });

/** Minutes from the start of `day` to a moment, which may fall on a later or earlier day. */
export function minutesFrom(day: string, moment: string): number {
  const days = Math.round((parse(moment).getTime() - parse(day).getTime()) / 86_400_000);
  return days * 24 * 60 + Number(moment.slice(11, 13)) * 60 + Number(moment.slice(14, 16));
}
