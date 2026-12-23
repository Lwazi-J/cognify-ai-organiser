import type { Booking } from "../../api";
import { useDetails } from "../../components/useDetails";
import { today } from "../../lib/dates";
import { clock, dayOf, detailsOf, isOn, monthDays } from "./dates";

const WEEK = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
const SHOWN = 3;

type Props = { month: string; entries: Booking[]; selected?: string; onSelect: (day: string) => void };

/** A month as a grid of days. On a phone each entry is a dot; tapping a day lists them. */
export default function MonthView({ month, entries, selected, onSelect }: Props) {
  const { about, card } = useDetails();
  return (
    <div className="month">
      {WEEK.map((name) => <span key={name} className="month-head" aria-hidden="true">{name}</span>)}
      {monthDays(month).map((day) => {
        const found = entries.filter((entry) => isOn(entry, day));
        const classes = ["month-day"];
        if (day.slice(0, 7) !== month.slice(0, 7)) classes.push("outside");
        if (day === today()) classes.push("now");
        if (day === selected) classes.push("selected");
        return (
          // The whole cell selects the day; the number is the button for keyboards and screen readers.
          <div key={day} className={classes.join(" ")} onClick={() => onSelect(day)}>
            <button type="button" className="month-number" aria-pressed={day === selected} aria-label={dayOf(day)}>
              {Number(day.slice(8))}
            </button>
            {found.slice(0, SHOWN).map((entry, index) => (
              <button key={index} type="button" {...about(detailsOf(entry))} className={`booking ${entry.kind}`}>
                {!entry.all_day && <time>{clock(entry.starts_at)}</time>} {entry.title}
              </button>
            ))}
            {found.length > SHOWN && <span className="muted small">+{found.length - SHOWN} more</span>}
          </div>
        );
      })}
      {card}
    </div>
  );
}
