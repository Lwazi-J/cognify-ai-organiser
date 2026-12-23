import type { Booking } from "../../api";
import { today } from "../../lib/dates";
import { clock, dayOf, isOn, monthDays } from "./dates";

const WEEK = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
const SHOWN = 3;

type Props = { month: string; entries: Booking[]; selected?: string; onSelect: (day: string) => void };

/** A month as a grid of days. On a phone each entry is a dot; tapping a day lists them. */
export default function MonthView({ month, entries, selected, onSelect }: Props) {
  return (
    <div className="month">
      {WEEK.map((name) => <span key={name} className="month-head" aria-hidden="true">{name}</span>)}
      {monthDays(month).map((day) => {
        const found = entries.filter((entry) => isOn(entry, day));
        const classes = ["month-day"];
        if (day.slice(0, 7) !== month.slice(0, 7)) classes.push("outside");
        if (day === today()) classes.push("now");
        return (
          <button key={day} type="button" className={classes.join(" ")} aria-pressed={day === selected}
            aria-label={`${dayOf(day)}${found.map((entry) => `, ${entry.title}`).join("")}`}
            onClick={() => onSelect(day)}>
            <span className="month-number">{Number(day.slice(8))}</span>
            {found.slice(0, SHOWN).map((entry, index) => (
              <span key={index} className={`booking ${entry.kind}`}>
                {!entry.all_day && <time>{clock(entry.starts_at)}</time>} {entry.title}
              </span>
            ))}
            {found.length > SHOWN && <span className="muted small">+{found.length - SHOWN} more</span>}
          </button>
        );
      })}
    </div>
  );
}
