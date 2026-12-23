import type { Block } from "../api";
import { clock, dayOf, minutesFrom } from "../lib/dates";
import type { Column } from "./Timetable";

const colour = (block: Block) => (block.kind === "task" ? (block.category ?? "study") : "booked");

const TYPES = { task: "Task", work: "Work", event: "Event", class: "Class", exam: "Exam" };
const typeOf = (block: Block) =>
  block.kind === "task" ? (block.category === "work" ? "Work task" : "Study task") : TYPES[block.kind];

/** A planned day as a timetable column. Working hours lie behind the work tasks placed in them. */
export function dayColumn(date: string, blocks: Block[]): Pick<Column, "day" | "items" | "shaded"> {
  const at = (block: Block) => ({ start: minutesFrom(date, block.start), end: minutesFrom(date, block.end) });
  return {
    day: date,
    shaded: blocks.filter((block) => block.kind === "work").map(at),
    items: blocks.filter((block) => block.kind !== "work").map((block) => ({
      ...at(block), title: block.title, time: `${clock(block.start)}–${clock(block.end)}`, kind: colour(block),
      details: {
        title: block.title,
        lines: [`${dayOf(block.start)}, ${clock(block.start)}–${clock(block.end)}`, typeOf(block)],
      },
    })),
  };
}
