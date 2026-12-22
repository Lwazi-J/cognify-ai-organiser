export type User = { name: string; email: string; calendar_granted: boolean };
export type Category = "work" | "study";
export type Priority = "high" | "medium" | "low";

export type TaskFields = {
  title: string;
  category: Category;
  group_name: string | null;
  due_at: string | null;
  priority: Priority;
  estimate_hours: number | null;
};

export type Task = TaskFields & {
  id: number;
  owner: string | null;
  is_mine: boolean;
  status: "open" | "done";
  source: "note" | "exam" | "typed";
  note_title: string | null;
  due_phrase: string | null;
  overdue: boolean;
  estimate_assumed: boolean;
};

export type Candidate = TaskFields & { owner: string | null; is_mine: boolean; due_phrase: string | null };
export type ReadNote = { id: number; title: string; summary: string; items: Candidate[] };

export type Profile = {
  kind: "student" | "employee" | "both";
  work_days: number[];
  work_start: string | null;
  work_end: string | null;
  sleep_hours: number;
  ready_hours: number;
  travel_hours: number;
  timezone: string;
};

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
};

export class ApiError extends Error {
  constructor(message: string, readonly noteId?: number) {
    super(message);
  }
}

async function send<T>(method: string, url: string, body?: unknown): Promise<T> {
  let response: Response;
  try {
    response = await fetch(url, {
      method,
      headers: { "X-Cognify": "1", ...(body ? { "Content-Type": "application/json" } : {}) },
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError("Cognify cannot be reached. Check that the server is running.");
  }
  if (response.status === 401 && url !== "/v1/me") window.location.assign("/");
  if (!response.ok) {
    const error = (await response.json().catch(() => null))?.error;
    throw new ApiError(error?.message ?? `Request failed: ${response.status}`, error?.note_id);
  }
  return response.status === 204 ? (undefined as T) : response.json();
}

/** The signed-in user, or null when there is no session. */
export async function fetchMe(): Promise<User | null> {
  const response = await fetch("/v1/me");
  if (response.status === 401) return null;
  if (!response.ok) throw new Error(`Request failed: ${response.status}`);
  return response.json();
}

export const signOut = () => send<void>("POST", "/auth/logout");
export const readNote = (text: string, written_on: string) =>
  send<ReadNote>("POST", "/v1/notes", { text, written_on });
export const retryNote = (id: number) => send<ReadNote>("POST", `/v1/notes/${id}/extract`);
export const confirmNote = (id: number, items: Candidate[]) =>
  send<Task[]>("POST", `/v1/notes/${id}/confirm`, { items });
export const listTasks = () => send<Task[]>("GET", "/v1/tasks");
export const addTask = (task: TaskFields) => send<Task>("POST", "/v1/tasks", task);
export const changeTask = (id: number, change: Partial<TaskFields> & { status?: Task["status"] }) =>
  send<Task>("PATCH", `/v1/tasks/${id}`, change);

export const getProfile = () => send<Profile | null>("GET", "/v1/profile");
export const saveProfile = (profile: Profile) => send<Profile>("PUT", "/v1/profile", profile);
export const getPlan = () => send<Plan>("GET", "/v1/plan/today");

/** Today's date as YYYY-MM-DD in the user's own time zone. */
export function today(): string {
  const now = new Date();
  return new Date(now.getTime() - now.getTimezoneOffset() * 60_000).toISOString().slice(0, 10);
}
