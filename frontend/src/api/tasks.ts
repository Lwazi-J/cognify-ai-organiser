import { send } from "./client";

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
  note_id: number | null;
  owner: string | null;
  is_mine: boolean;
  status: "open" | "done";
  source: "note" | "exam" | "typed";
  note_title: string | null;
  due_phrase: string | null;
  overdue: boolean;
  estimate_assumed: boolean;
};

export const listTasks = () => send<Task[]>("GET", "/v1/tasks");
export const addTask = (task: TaskFields) => send<Task>("POST", "/v1/tasks", task);
export const changeTask = (id: number, change: Partial<TaskFields> & { status?: Task["status"] }) =>
  send<Task>("PATCH", `/v1/tasks/${id}`, change);
export const renameGroup = (old: string, name: string) =>
  send<{ moved: number }>("POST", "/v1/tasks/rename-group", { old, new: name });
