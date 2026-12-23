import { send } from "./client";
import type { Category, Task } from "./tasks";

export type PlanTask = Task & { band: number; reason: string; fits: boolean; waits_for_work: boolean; hours_left_over: number };
export type Block = {
  start: string;
  end: string;
  kind: "task" | "work" | "event" | "class" | "exam";
  title: string;
  category?: Category;
  task_id?: number;
};
export type Plan = {
  now: string;
  bed: string;
  wake: string;
  bed_passed: boolean;
  sleep_possible_hours: number;
  default_wake: boolean;
  night_shift: boolean;
  first_commitment: { title: string; at: string } | null;
  free_hours: number;
  work_hours: number;
  tasks: PlanTask[];
  blocks: Block[];
  clashes: string[];
  all_day: string[];
};

export type WeekDay = {
  date: string;
  past: boolean;
  done: string[];
  all_day: string[];
  blocks: Block[];
  free_hours: number;
  bed: string | null;
};
export type Week = { days: WeekDay[]; unplaced: PlanTask[] };

export const getPlan = () => send<Plan>("GET", "/v1/plan/today");
export const getWeek = (offset: number) => send<Week>("GET", `/v1/plan/week?offset=${offset}`);
